from fastapi import APIRouter, Depends

from core.access import allow
from core.db import transaction
from domain import inventory, strikes, trial_card
from domain.contracts import StrikeInput

router = APIRouter(tags=["Clapper inventory and single strikes"])


@router.get("/plates")
def plates(_user=Depends(allow())):
    with transaction() as conn:
        return conn.execute("SELECT * FROM wood_plates ORDER BY serial").fetchall()


@router.get("/clapper-sets")
def sets(_user=Depends(allow())):
    with transaction() as conn:
        return conn.execute("SELECT * FROM clapper_sets ORDER BY code").fetchall()


@router.get("/clapper-sets/{key}")
def set_detail(key:int,_user=Depends(allow())):
    with transaction() as conn:
        return inventory.holder(conn,key)


@router.post("/plates/{key}/strikes",status_code=202)
def strike(key:int,body:StrikeInput,_user=Depends(allow("operator"))):
    with transaction() as conn:
        return strikes.store(conn,key,body)


@router.post("/strikes/{key}/retry", status_code=202)
def retry_strike(key: int, _user=Depends(allow("operator"))):
    with transaction() as conn:
        return strikes.retry(conn, key)


@router.get("/trial-cards/by-plate/{serial}")
def trial_card_for_plate(serial: str, _user=Depends(allow())):
    with transaction() as conn:
        return trial_card.for_plate(conn, serial)


@router.get("/strikes/{key}")
def read_strike(key:int,_user=Depends(allow())):
    with transaction() as conn:
        return strikes.get(conn,key)
