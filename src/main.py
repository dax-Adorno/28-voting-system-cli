import sqlite3
from pathlib import Path


DB_PATH = Path("voting_system.db")
CANDIDATES = ["Alicia", "BobMarley", "CharlieChaplin"]


def get_connection() -> sqlite3.Connection:
    return sqlite3.connect(DB_PATH)


def create_tables() -> None:
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS voters (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                has_voted INTEGER NOT NULL DEFAULT 0
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS votes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                voter_id INTEGER NOT NULL UNIQUE,
                candidate TEXT NOT NULL,
                FOREIGN KEY (voter_id) REFERENCES voters (id)
            )
        """)
        conn.commit()


def register_voter() -> None:
    username = input("Nombre del votante: ").strip()

    if not username:
        print("El nombre no puede estar vacío.")
        return

    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO voters (username) VALUES (?)",
                (username,)
            )
            conn.commit()
        print("Votante registrado correctamente.")
    except sqlite3.IntegrityError:
        print("Ese votante ya existe.")


def list_candidates() -> None:
    print("\n--- CANDIDATOS ---")
    for index, candidate in enumerate(CANDIDATES, start=1):
        print(f"{index}. {candidate}")


def cast_vote() -> None:
    username = input("Nombre del votante: ").strip()

    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT id, has_voted FROM voters WHERE username = ?",
            (username,)
        )
        voter = cursor.fetchone()

        if not voter:
            print("Ese votante no está registrado.")
            return

        voter_id, has_voted = voter

        if has_voted:
            print("Este votante ya emitió su voto.")
            return

        list_candidates()

        try:
            option = int(input("Elige un candidato por número: ").strip())
            if option < 1 or option > len(CANDIDATES):
                print("Opción inválida.")
                return
        except ValueError:
            print("Debes ingresar un número válido.")
            return

        selected_candidate = CANDIDATES[option - 1]

        conn.execute(
            "INSERT INTO votes (voter_id, candidate) VALUES (?, ?)",
            (voter_id, selected_candidate)
        )
        conn.execute(
            "UPDATE voters SET has_voted = 1 WHERE id = ?",
            (voter_id,)
        )
        conn.commit()

    print(f"Voto registrado correctamente para {selected_candidate}.")


def show_results() -> None:
    print("\n--- RESULTADOS ---")

    with get_connection() as conn:
        cursor = conn.execute("""
            SELECT candidate, COUNT(*) as total
            FROM votes
            GROUP BY candidate
            ORDER BY total DESC, candidate ASC
        """)
        rows = cursor.fetchall()

    if not rows:
        print("Aún no hay votos registrados.")
        return

    for candidate, total in rows:
        print(f"{candidate}: {total} voto(s)")


def show_menu() -> None:
    print("\n" + "=" * 50)
    print("          VOTING SYSTEM CLI")
    print("=" * 50)
    print("1. Registrar votante")
    print("2. Ver candidatos")
    print("3. Emitir voto")
    print("4. Ver resultados")
    print("5. Salir")


def main() -> None:
    create_tables()

    while True:
        show_menu()
        option = input("Elige una opción: ").strip()

        if option == "1":
            register_voter()
        elif option == "2":
            list_candidates()
        elif option == "3":
            cast_vote()
        elif option == "4":
            show_results()
        elif option == "5":
            print("\nGracias por usar este proyecto.")
            print("Portfolio: https://dax-adorno.github.io/")
            break
        else:
            print("Opción inválida. Intenta nuevamente.")


if __name__ == "__main__":
    main()