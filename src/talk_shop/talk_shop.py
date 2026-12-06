# =====================================================================================
#                                     IMPORTS
# =====================================================================================
from lark import Lark, Token, Tree
from lark.exceptions import LarkError, UnexpectedEOF, UnexpectedInput
from argparse import ArgumentParser
from pathlib import Path
from dataclasses import dataclass

# ======================================================================================
#                                     DATA MODEL
# ======================================================================================
@dataclass
class Product:
    name: str
    price: float
    stock: int


products: dict[str, Product] = {
    "monorail": Product(name="Monorail", price=1449.99, stock=30),
    "hewlett_packard": Product(name="Hewlett Packard", price=1849.99, stock=23),
    "compaq": Product(name="COMPAQ", price=2399.99, stock=8),
}

# =====================================================================================
#                                      NLP
# =====================================================================================

#
# How much is the jacket
#
#

def load_grammar(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        print(f"Grammar file '{path}' does not exist.")
    except IsADirectoryError:
        print(f"'{path}' is a directory, not a grammar file.")
    except PermissionError:
        print(f"No permission to read grammar file '{path}'.")
    except UnicodeDecodeError:
        print(f"Grammar file '{path}' is not a valid UTF-8 text file.")
    except OSError as e:
        print(f"Unable to read grammar file '{path}': {e}")
    return None


def get_item(node: Tree) -> str | None:
    item = "_".join(node.find_token("ITEM"))
    if item not in products:
        item = item.removesuffix("s")
    if item not in products:
        return None
    return item

def pretty_print(node: Tree|Token, depth: int=0)->None:
    if isinstance(node, Token):
        print("  "*depth + f"{node.type} = {node}")
        return
    print("  "*depth + node.data)
    for subtree in node.children:
        pretty_print(subtree, depth+1)
    

def process_query(parser: Lark, query: str)->str:
    try:
        tree = parser.parse(query)
    except UnexpectedEOF:
        return "The question is incomplete."
    except UnexpectedInput as e:
        return f"I don't understand the question (problem at column {e.column})."
    query_node: Tree | Token = tree.children[0]
    if isinstance(query_node, Token):
        return "Unable to process query."
    if query_node.data == "price_question":
        item=get_item(query_node)        
        if item is None:
            return "We don't have this product."
        return f"The {item} costs {products[str(item)].price}$"
    elif query_node.data in ("quantity_question", "stock_question"):
        item=get_item(query_node)
        if item is None:
            return "We don't have this product."
        if products[str(item)].stock==0:
            return "There is no products on stock."
        return f"There is {products[str(item)].stock} {item} on stock"

    return "Unable to process query."

# =====================================================================================
#                                        MAIN
# =====================================================================================
def main()->None:
    arg_parser = ArgumentParser(description="Talk shop chatbot")
    arg_parser.add_argument("-g", "--grammar", type=Path, default=Path("grammar.txt"),
                            help="path to the grammar file (default: grammar.txt)")
    args = arg_parser.parse_args()
    grammar = load_grammar(args.grammar)
    if grammar is None:
        return
    try:
        parser = Lark(grammar, parser="earley")
    except LarkError as e:
        print(f"Grammar file '{args.grammar}' is invalid: {e}")
        return
    while True:
        try:
            query = input("Query : ")
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            return
        if query.strip() == "END":
            print("Bye!")
            return
        print(process_query(parser, query))

if __name__ == "__main__":
    main()
