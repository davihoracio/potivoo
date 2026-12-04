"""Baixa os CSVs mensais do VRA (ANAC) usados no projeto para data/raw/.

Uso, na raiz do repo:
    python -m src.download                    # baixa o zip da release do projeto e confere os checksums
    python -m src.download --anac             # baixa mês a mês direto da ANAC (lento)
    python -m src.download --write-checksums  # regrava data/checksums.sha256
"""

import argparse
import hashlib
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path
from urllib.parse import quote

from .validate import validar_colunas

RELEASE_URL = (
    "https://github.com/davihoracio/potivoo/releases/download/"
    "dados-v1/vra-2024-11_2026-10.zip"
)
ANAC_URL = (
    "https://sistemas.anac.gov.br/dadosabertos/"
    "Voos e operações aéreas/Voo Regular Ativo (VRA)"
)
FIRST_MONTH = (2024, 11)
LAST_MONTH = (2026, 10)

MONTH_NAMES = [
    "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
]

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
CHECKSUMS_FILE = ROOT / "data" / "checksums.sha256"


def months() -> list[tuple[int, int]]:
    year, month = FIRST_MONTH
    result = []
    while (year, month) <= LAST_MONTH:
        result.append((year, month))
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return result


def file_name(year: int, month: int) -> str:
    return f"VRA_{year}{month:02d}.csv"


def anac_file_name(year: int, month: int) -> str:
    """Nome usado pela ANAC e pelo zip da release, sem zero no mês."""
    return f"VRA_{year}{month}.csv"


def rename_old_files() -> None:
    """Renomeia CSVs já baixados com o nome da ANAC, para não duplicar meses."""
    for year, month in months():
        old = RAW_DIR / anac_file_name(year, month)
        if old.exists():
            old.replace(RAW_DIR / file_name(year, month))


def missing_files() -> list[tuple[int, int]]:
    return [(y, m) for y, m in months() if not (RAW_DIR / file_name(y, m)).exists()]


def download_release() -> None:
    if not missing_files():
        print("todos os CSVs já estão em data/raw/")
        return

    print("baixando o zip da release dados-v1")
    with tempfile.TemporaryDirectory() as tmp:
        zip_path = Path(tmp) / "vra.zip"
        urllib.request.urlretrieve(RELEASE_URL, zip_path)
        with zipfile.ZipFile(zip_path) as zf:
            for year, month in missing_files():
                member = zf.getinfo(anac_file_name(year, month))
                member.filename = file_name(year, month)
                zf.extract(member, RAW_DIR)
    print(f"CSVs extraídos em {RAW_DIR.relative_to(ROOT)}/")


def anac_url(year: int, month: int) -> str:
    folder = f"{month:02d} - {MONTH_NAMES[month - 1]}"
    return quote(f"{ANAC_URL}/{year}/{folder}/{anac_file_name(year, month)}", safe=":/")


def download_anac() -> None:
    for year, month in missing_files():
        target = RAW_DIR / file_name(year, month)
        partial = target.with_suffix(".part")
        print(f"baixando: {target.name}")
        urllib.request.urlretrieve(anac_url(year, month), partial)
        partial.rename(target)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_checksums() -> None:
    lines = [f"{sha256(RAW_DIR / file_name(y, m))}  {file_name(y, m)}" for y, m in months()]
    CHECKSUMS_FILE.write_text("\n".join(lines) + "\n")
    print(f"checksums gravados em {CHECKSUMS_FILE.relative_to(ROOT)}")


def verify_checksums() -> bool:
    expected = dict(
        reversed(line.split(maxsplit=1)) for line in CHECKSUMS_FILE.read_text().splitlines()
    )
    divergent = [
        name for name, digest in expected.items() if sha256(RAW_DIR / name) != digest
    ]
    if divergent:
        print("arquivos diferentes dos registrados (a ANAC pode ter republicado):")
        for name in divergent:
            print(f"  {name}")
        return False

    print(f"{len(expected)} arquivos conferem com data/checksums.sha256")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--anac", action="store_true", help="baixar direto da ANAC")
    parser.add_argument("--write-checksums", action="store_true")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    rename_old_files()
    if args.anac:
        download_anac()
    else:
        download_release()

    try:
        validar_colunas([RAW_DIR / file_name(y, m) for y, m in months()])
    except ValueError as erro:
        print(erro)
        sys.exit(1)

    if args.write_checksums:
        write_checksums()
    elif not verify_checksums():
        sys.exit(1)


if __name__ == "__main__":
    main()
