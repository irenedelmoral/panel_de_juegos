
from database import Game, Category, game_categories

from json import load
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session


def populate(session: Session, file: Path) -> None:

    if not file.exists():
        raise FileNotFoundError(
            "File for populating database doesn't exist."
        )

    if file.is_dir():
        raise ValueError(
            "File for populating database must be a .json file, not a directory."
        )

    if file.suffix != ".json":
        raise ValueError(
            "File for populating database must be a .json file."
        )

    with file.open("r", encoding="utf-8") as json_file:
        data = load(json_file)

    if not isinstance(data, list):
        raise ValueError(
            "File for populating database must be a list of game dictionaries."
        )

    game_required_keys = {
        "title",
        "description",
        "year",
        "img_url",
        "categories",
    }

    with session.begin():
        for game_data in data:

            if not isinstance(game_data, dict):
                raise ValueError(
                    "File for populating database must be a list of game dictionaries."
                )

            missing_required_keys = (
                game_required_keys - game_data.keys()
            )

            if missing_required_keys:
                raise ValueError(
                    f"Game dictionaries must contain the following keys: "
                    f"{', '.join(sorted(game_required_keys))}. "
                    f"Missing: {', '.join(sorted(missing_required_keys))}"
                )

            game_data = game_data.copy()

            categories = game_data.pop("categories")
            game_data.pop("id", None)

            unknown_keys = (
                game_data.keys() - set(Game.__table__.columns.keys())
            )

            if unknown_keys:
                raise ValueError(
                    f"Game dictionary contains unknown key(s): "
                    f"{', '.join(sorted(unknown_keys))}"
                )

            statement = (
                insert(Game)
                .values(**game_data)
                .returning(Game.id)
            )

            idgame = session.execute(statement).scalar_one()

            for category in categories:

                statement = (
                    insert(Category)
                    .values(value=category)
                    .on_conflict_do_nothing(
                        index_elements=[Category.value]
                    )
                    .returning(Category.id)
                )

                idcat = session.execute(
                    statement
                ).scalar_one_or_none()

                if idcat is None:
                    statement = select(Category.id).where(
                        Category.value == category
                    )

                    idcat = session.execute(
                        statement
                    ).scalar_one()

                statement = insert(game_categories).values(
                    idcat=idcat,
                    idgame=idgame,
                )

                session.execute(statement)