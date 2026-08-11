import typer

from mygit.cli.init import init
from mygit.cli.status import status
from mygit.cli.add import add
from mygit.cli.commit import commit
from mygit.cli.log import log
from mygit.cli.show import show
from mygit.cli.cat_file import cat_file
from mygit.cli.branch import branch
from mygit.cli.checkout import checkout
from mygit.cli.diff import diff
from mygit.cli.reset import reset
from mygit.cli.merge import merge
app = typer.Typer()


@app.callback()
def main() -> None:
    """MyGit command-line interface."""
    pass


app.command(name="init")(init)
app.command(name="status")(status)
app.command(name="add")(add)
app.command(name="init")(init)
app.command(name="commit")(commit)
app.command(name="log")(log)
app.command(name="show")(show)
app.command(name="cat-file")(cat_file)
app.command(name="branch")(branch)
app.command(name="checkout")(checkout)
app.command()(diff)
app.command()(reset)
app.command()(merge)