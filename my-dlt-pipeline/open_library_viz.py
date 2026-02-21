"""
Open Library pipeline – Top authors and books over time.

Uses dlt dataset + Ibis for data access.
Run the pipeline first: python open_library_pipeline.py
Then: marimo edit open_library_viz.py
"""

import marimo

app = marimo.App()


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import ibis
    import plotly.express as px
    from open_library_pipeline import pipeline
    return (mo, pd, ibis, px, pipeline)


@app.cell
def _(pipeline):
    dataset = pipeline.dataset()
    dataset_name = pipeline.dataset_name
    ibis_conn = dataset.ibis()
    return (dataset, dataset_name, ibis_conn)


@app.cell
def _(ibis_conn, dataset_name):
    books = ibis_conn.table("books", database=dataset_name)
    return (books,)


@app.cell
def _(books):
    books_df = books.execute()
    return (books_df,)


@app.cell
def _(books_df, ibis_conn, dataset_name):
    # dlt may keep author list in books (author_name) or in child table books__author_name
    author_col = None
    for cand in ("author_name", "author_names", "authors"):
        if cand in books_df.columns:
            author_col = cand
            break
    if author_col is None:
        author_col = next(
            (c for c in books_df.columns if "author" in c.lower() and c != "author_key"),
            None,
        )
    if author_col is not None:
        authors_exploded = books_df.explode(author_col).dropna(subset=[author_col])
        author_counts = authors_exploded[author_col].value_counts().head(10)
    else:
        # Child table: books__author_name (dlt normalizes lists to separate tables)
        child_name = "books__author_name"
        try:
            child = ibis_conn.table(child_name, database=dataset_name)
            child_df = child.execute()
        except Exception:
            raise KeyError(
                f"No author column or table. books columns: {list(books_df.columns)}"
            )
        # Child table: value or author_name for the list element; skip _dlt_* keys
        skip = {"_dlt_id", "_dlt_parent_id"}
        value_col = next(
            (c for c in ("value", "author_name", "name") if c in child_df.columns),
            next((c for c in child_df.columns if c not in skip), child_df.columns[0]),
        )
        author_counts = child_df[value_col].value_counts().head(10)
    top_authors_df = author_counts.reset_index()
    top_authors_df.columns = ["author", "book_count"]
    return (top_authors_df,)


@app.cell
def _(mo, px, top_authors_df):
    fig_bar = px.bar(
        top_authors_df,
        x="author",
        y="book_count",
        title="Top 10 authors by book count",
        labels={"author": "Author", "book_count": "Number of books"},
        text_auto=True,
    )
    fig_bar.update_layout(
        xaxis_tickangle=-45,
        xaxis_title="",
        margin=dict(b=120),
    )
    mo.ui.plotly(fig_bar)
    return (fig_bar,)


@app.cell
def _(books):
    books_by_year_expr = (
        books.group_by(books.first_publish_year)
        .agg(book_count=books.count())
        .order_by(books.first_publish_year)
    )
    books_by_year_df = books_by_year_expr.execute()
    books_by_year_df = books_by_year_df.dropna(subset=["first_publish_year"])
    return (books_by_year_df,)


@app.cell
def _(mo, px, books_by_year_df):
    fig_line = px.line(
        books_by_year_df,
        x="first_publish_year",
        y="book_count",
        title="Books over time (by first publish year)",
        labels={"first_publish_year": "Year", "book_count": "Number of books"},
        markers=True,
    )
    fig_line.update_layout(
        xaxis_title="First publish year",
        yaxis_title="Number of books",
    )
    mo.ui.plotly(fig_line)
    return (fig_line,)


if __name__ == "__main__":
    app.run()
