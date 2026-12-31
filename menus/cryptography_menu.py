"""Cryptography laboratory menu (Part II): RSA and Diffie-Hellman."""

from algorithms.diffie_hellman import suggest_parameters
from algorithms.rsa import suggest_primes
from education.catalog import get_module
from menus.lab_menu import ask_values, choose_example, run_module
from utils import ui


def _rsa_menu() -> None:
    """RSA submenu. The last generated key pair is offered as default values for the next steps."""
    keys: dict = {}
    options = [("1", "Generate keys (enter p and q)"), ("2", "Generate keys with suggested primes"), ("3", "Encrypt a number"),
               ("4", "Decrypt a number"), ("5", "Encrypt, decrypt and verify"), ("6", "Load an example"), ("0", "Back")]
    while True:
        ui.console.clear()
        ui.show_banner()
        ui.show_menu("RSA", options)
        ui.console.print("[dim]Educational RSA: tiny numbers, no padding. Never use it to protect real data.[/]")
        choice = ui.ask_choice(["1", "2", "3", "4", "5", "6", "0"])
        if choice == "0":
            return
        if choice in ("1", "2", "6"):
            module = get_module("rsa-keys")
            if choice == "1":
                values = ask_values(module)
            elif choice == "2":
                p, q = suggest_primes()
                values = {"p": str(p), "q": str(q), "e": ""}
                ui.info(f"Suggested primes: p = {p}, q = {q}")
            else:
                values = choose_example(module)
                if values is None:
                    continue
            report = run_module(module, values)
            if report is not None:
                keys = {k: str(v) for k, v in report.data.items() if k in ("e", "d", "n")}
        else:
            module = get_module({"3": "rsa-encrypt", "4": "rsa-decrypt", "5": "rsa-roundtrip"}[choice])
            defaults = dict(keys)
            if keys:
                ui.info("Using the last generated key pair as default values.")
            if choice == "4":
                defaults.pop("e", None)
            run_module(module, ask_values(module, defaults))
        ui.pause()


def _dh_menu() -> None:
    module = get_module("diffie-hellman")
    options = [("1", "Enter parameters"), ("2", "Use suggested parameters"), ("3", "Load an example"), ("0", "Back")]
    while True:
        ui.console.clear()
        ui.show_banner()
        ui.show_menu("Diffie–Hellman", options)
        ui.console.print("[dim]A key-exchange protocol, not an encryption algorithm. Simulation: private values are shown for teaching.[/]")
        choice = ui.ask_choice(["1", "2", "3", "0"])
        if choice == "0":
            return
        if choice == "1":
            values = ask_values(module)
        elif choice == "2":
            values = {k: str(v) for k, v in suggest_parameters().items()}
            ui.info("Suggested values: " + ", ".join(f"{k} = {v}" for k, v in values.items()))
        else:
            values = choose_example(module)
            if values is None:
                continue
        run_module(module, values)
        ui.pause()


def run() -> None:
    options = [("1", "RSA"), ("2", "Diffie–Hellman"), ("0", "Return to main menu")]
    while True:
        ui.console.clear()
        ui.show_banner()
        ui.show_menu("Cryptography Laboratory", options)
        choice = ui.ask_choice(["1", "2", "0"])
        if choice == "0":
            return
        _rsa_menu() if choice == "1" else _dh_menu()
