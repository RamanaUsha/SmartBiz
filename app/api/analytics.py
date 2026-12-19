import pandas as pd

from fastapi import APIRouter, Body, Depends, HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user_db import UserDB
from app.models.analytics_history_db import AnalyticsHistoryDB

from app.services.analytics_service import (
    generate_business_analytics
)

from app.utils.auth import get_current_user


router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


@router.post("/business-overview")
def business_overview(
    payload: dict = Body(...),
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate and save business analytics
    for the authenticated user.
    """

    try:
        if "sales" not in payload or "inventory" not in payload:
            raise ValueError(
                "Both sales and inventory data are required"
            )

        if not isinstance(payload["sales"], list):
            raise ValueError("Sales data must be a list")

        if not isinstance(payload["inventory"], list):
            raise ValueError("Inventory data must be a list")

        sales_dataframe = pd.DataFrame(payload["sales"])
        inventory_dataframe = pd.DataFrame(payload["inventory"])

        analytics = generate_business_analytics(
            sales_dataframe,
            inventory_dataframe
        )

        # Convert analytics into JSON-compatible data
        analytics_data = jsonable_encoder(analytics)

        # Save analytics for the current user
        history = AnalyticsHistoryDB(
            user_id=current_user.user_id,
            analytics_data=analytics_data
        )

        db.add(history)
        db.commit()
        db.refresh(history)

        return {
            "message": "Business analytics generated successfully",
            **analytics_data
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.get("/latest")
def get_latest_analytics(
    current_user: UserDB = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Retrieve the latest analytics for the
    authenticated user.
    """

    history = (
        db.query(AnalyticsHistoryDB)
        .filter(
            AnalyticsHistoryDB.user_id == current_user.user_id
        )
        .order_by(AnalyticsHistoryDB.history_id.desc())
        .first()
    )

    if history is None:
        return {
            "message": "No saved analytics found",
            "analytics": None
        }

    return {
        "message": "Latest analytics retrieved successfully",
        "analytics": history.analytics_data
    }