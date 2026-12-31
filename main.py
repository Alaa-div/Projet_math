"""CryptoLab: terminal application (entry point and main menu).

The terminal and the website share the same algorithms, explanations and input
validation; this file only routes the user to the laboratories.
"""

from menus import cryptography_menu, mathematics_menu
from utils import ui

ABOUT_TEXT = """CryptoLab is an educational laboratory covering exactly:

Part I: Arithmetic and number theory
  PGCD, Euclid's algorithm, Bézout, Gauss, the Diophantine equation ax + by = c,
  PPCM, Fermat's little theorem, Euler's totient, the modular inverse.

Part II: Cryptography
  RSA and Diffie–Hellman, built from the tools of Part I.

Every calculation shows its intermediate steps and a verification.
The same laboratories are available as a website: python -m flask --app web.app run

SECURITY NOTICE: the cryptography here is educational. It uses tiny numbers and no
padding, and must NEVER be used to protect real data."""


def show_about() -> None:
    ui.show_panel("About CryptoLab", ABOUT_TEXT)
    ui.pause()


def main() -> None:
    options = [("1", "Mathematics Laboratory"), ("2", "Cryptography Laboratory"), ("3", "About CryptoLab"), ("0", "Exit")]
    while True:
        ui.console.clear()
        ui.show_banner()
        ui.show_menu("Main Menu", options)
        choice = ui.ask_choice(["1", "2", "3", "0"])
        if choice == "1":
            mathematics_menu.run()
        elif choice == "2":
            cryptography_menu.run()
        elif choice == "3":
            show_about()
        else:
            ui.success("Goodbye!")
            return


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        ui.console.print()
        ui.info("Interrupted. Goodbye!")
