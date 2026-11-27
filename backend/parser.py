from argparse import ArgumentParser, RawTextHelpFormatter, BooleanOptionalAction
from dataclasses import dataclass
from pathlib import Path

from textwrap import dedent
from typing import Optional

@dataclass
class Args:
    _URI: str
    _RESET: bool
    _PATH: Path
    
    @property
    def URI(self) -> str:
        """
        The PostgreSQL connection URI.
        """
        return self._URI
    
    @property
    def RESET(self) -> bool:
        """
        Whether to reset the database.
        """
        return self._RESET
    
    @property
    def PATH(self) -> Path:
        """
        Path to data file to populate the database.
        """
        return self._PATH
    

class Parser:
    def __init__(self):
        self.__parser: Optional[ArgumentParser] = None
        
    def __create_parser(self) -> ArgumentParser:
        parser = ArgumentParser(
            formatter_class=RawTextHelpFormatter,
            description=dedent(
                """
                Create and run an API for games.
                
                This program requires a postgreSQL database for storing data. For connnecting to said database
                the parametter \033[1;36m--uri\033[0m is needed. Additionaly, for creating the required structure and populating
                the database with some default data we provide the argument \033[1;36m--reset\033[0m, which will drop the tables
                and create them with the right schema as well as insert some default examples.
                
                \033[1;31mNOTE\033[0m: \033[1;36m--path\033[0m should specify the path in which the default data to load is. By default assumes
                there is a file with path ./data.json containing initial data.
                """
            )
        )
        
        parser.add_argument(
            "-u", "--uri",
            help="The connection URI to the PostgreSQL database. Must follow the classic structure of postgresql://username:password@ip:port/dbname",
            default=None,
            required=True,
            type=str
        )
            
        parser.add_argument(
            "-r", "--reset",
            action=BooleanOptionalAction,
            default=True,
            help=(
                "Whether to reset the database before running (default: enabled). "
                "Use --no-reset to disable the reset."
            ),
        )
        
        parser.add_argument(
            "-p", "--path",
            help="Relative path to the file containing data to populate the database.",
            required=False,
            default="./data.json",
            type=str
        )
        
        return parser
    
    def parse(self):
        if self.__parser is None:
            self.__parser = self.__create_parser()
            
        args = self.__parser.parse_args()
        
        return Args(
            _URI = args.uri,
            _RESET = args.reset,
            _PATH = Path(args.path)
        )