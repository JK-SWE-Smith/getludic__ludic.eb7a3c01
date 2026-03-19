from typing import Self, override

from examples import Page, init_db

from ludic.attrs import Attrs, GlobalAttrs
from ludic.catalog.buttons import ButtonDanger
from ludic.catalog.headers import H1, H2
from ludic.catalog.quotes import Quote
from ludic.catalog.tables import Table, TableHead, TableRow
from ludic.web import Endpoint, LudicApp
from ludic.web.exceptions import NotFoundError

db = init_db()
app = LudicApp(debug=True)


class PersonAttrs(Attrs):
    id: str
    name: str
    email: str
    active: bool


class PeopleAttrs(Attrs):
    people: list[PersonAttrs]


@app.get("/")
def index() -> Page:
    return Page(
        H1("Delete Row"),
        Quote(
            "This example shows how to implement a delete button that removes "
            "a table row upon completion.",
            source_url="https://htmx.org/examples/delete-row/",
        ),
        H2("Demo"),
        PeopleTable.get(),
    )


@app.endpoint("/people/{id}")
class PersonRow(Endpoint[PersonAttrs]):

    @classmethod
    def delete(cls, id: str) -> None:
        """Delete a person from the database."""
        if id in db.people:
            del db.people[id]

    @override
    def render(self) -> TableRow:
        """Render the person as a table row."""
        return TableRow(
            self.attrs["name"],
            self.attrs["email"],
            "Yes" if self.attrs["active"] else "No",
            ButtonDanger(
                "Delete",
                hx_delete=f"/people/{self.attrs['id']}",
            ),
        )


@app.endpoint("/people/")
class PeopleTable(Endpoint[PeopleAttrs]):
    styles = {'tr.htmx-swapping td': {'opacity': '0', 'transition':
        'opacity 1s ease-out'}}

    @classmethod
    def get(cls) -> Self:
        """TODO: Implement this function"""
        people = list(db.people.values())
        return cls(PeopleAttrs(people=people))

    @override
    def render(self) -> Table[TableHead, PersonRow]:
        """TODO: Implement this function"""
        return Table(
            TableHead(
                TableRow("Name", "Email", "Status", "Action")
            ),
            *[
                PersonRow(PersonAttrs(
                    id=person.id,
                    name=person.name,
                    email=person.email,
                    active=person.active,
                ))
                for person in self.attrs["people"]
            ],
        )
