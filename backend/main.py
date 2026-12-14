
import os
from pathlib import Path
from datetime import datetime, timezone
from uuid import UUID

import pandas as pd

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse

from sqlalchemy.orm import Session

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from backend.gemini_service import ask_gemini
from backend.database import get_db
from backend.models import Conversation, Message


# =====================================================
# ENVIRONMENT CONFIGURATION
# =====================================================

load_dotenv()


# =====================================================
# FASTAPI APPLICATION
# =====================================================

app = FastAPI(
    title="RetailPulse AI API",
    description="Retail intelligence and analytics backend",
    version="1.0.0"
)


# =====================================================
# RATE LIMITING CONFIGURATION
# =====================================================

limiter = Limiter(key_func=get_remote_address)

app.state.limiter = limiter

app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)


# =====================================================
# CORS CONFIGURATION
# =====================================================

FRONTEND_URLS = os.getenv(
    "FRONTEND_URLS",
    "http://localhost:5173"
)

allowed_origins = [
    url.strip()
    for url in FRONTEND_URLS.split(",")
    if url.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =====================================================
# REQUEST BODY SIZE LIMIT
# =====================================================

MAX_REQUEST_BODY_SIZE = 1 * 1024 * 1024  # 1 MB


class RequestSizeLimitMiddleware:

    def __init__(self, app, max_body_size=MAX_REQUEST_BODY_SIZE):
        self.app = app
        self.max_body_size = max_body_size

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        content_length = headers.get(b"content-length")

        if content_length:
            try:
                if int(content_length) > self.max_body_size:
                    await self.send_error(
                        scope,
                        receive,
                        send,
                        413,
                        "Request body too large. Maximum allowed size is 1 MB."
                    )
                    return

            except ValueError:
                await self.send_error(
                    scope,
                    receive,
                    send,
                    400,
                    "Invalid Content-Length header."
                )
                return

        body_chunks = []
        body_size = 0

        while True:
            message = await receive()

            if message["type"] == "http.disconnect":
                return

            if message["type"] != "http.request":
                continue

            chunk = message.get("body", b"")
            body_size += len(chunk)

            if body_size > self.max_body_size:
                await self.send_error(
                    scope,
                    receive,
                    send,
                    413,
                    "Request body too large. Maximum allowed size is 1 MB."
                )
                return

            body_chunks.append(chunk)

            if not message.get("more_body", False):
                break

        body = b"".join(body_chunks)
        body_sent = False

        async def replay_receive():

            nonlocal body_sent

            if not body_sent:
                body_sent = True

                return {
                    "type": "http.request",
                    "body": body,
                    "more_body": False
                }

            return await receive()

        await self.app(scope, replay_receive, send)

    async def send_error(
        self,
        scope,
        receive,
        send,
        status_code,
        detail
    ):

        response = JSONResponse(
            status_code=status_code,
            content={"detail": detail}
        )

        await response(scope, receive, send)


app.add_middleware(
    RequestSizeLimitMiddleware,
    max_body_size=MAX_REQUEST_BODY_SIZE
)


# =====================================================
# PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed" / "analysis"
FORECAST_DIR = BASE_DIR / "data" / "processed" / "forecasting"

MONTHLY_SALES_FILE = DATA_DIR / "monthly_sales.csv"
BUSINESS_KPIS_FILE = DATA_DIR / "business_kpis.csv"
TOP_PRODUCTS_FILE = DATA_DIR / "top_products.csv"
CUSTOMER_SEGMENTS_FILE = DATA_DIR / "rfm_business_insights.csv"

MODEL_EVALUATION_FILE = FORECAST_DIR / "fair_benchmark_summary.csv"
FORECAST_FILE = FORECAST_DIR / "corrected_demand_forecasts.csv"
UNCERTAINTY_FILE = FORECAST_DIR / "forecast_uncertainty_report.csv"
INVENTORY_FILE = FORECAST_DIR / "inventory_intelligence.csv"


# =====================================================
# REUSABLE CSV LOADER
# =====================================================

def load_csv(file_path: Path, error_message: str):

    try:
        return pd.read_csv(file_path)

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail=error_message
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to load the requested dataset."
        )


# =====================================================
# BASIC APIs
# =====================================================

@app.get("/")
def home():

    return {
        "message": "Welcome to RetailPulse AI API",
        "status": "running"
    }


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "RetailPulse AI Backend"
    }


# =====================================================
# SALES ANALYTICS APIs
# =====================================================

@app.get("/api/sales/monthly")
def get_monthly_sales():

    df = load_csv(
        MONTHLY_SALES_FILE,
        "Monthly sales dataset not found."
    )

    records = df.to_dict(orient="records")

    return {
        "success": True,
        "source": "Historical Online Retail II dataset",
        "currency": "GBP",
        "total_records": len(records),
        "data": records
    }


@app.get("/api/sales/summary")
def get_sales_summary():

    df = load_csv(
        BUSINESS_KPIS_FILE,
        "Business KPI dataset not found."
    )

    metrics = dict(zip(df["Metric"], df["Value"]))

    try:

        return {
            "success": True,
            "source": "Historical Online Retail II dataset",
            "currency": "GBP",
            "data": {
                "total_revenue": float(metrics["Total Revenue"]),
                "total_orders": int(metrics["Total Orders"]),
                "total_units_sold": int(metrics["Total Units Sold"]),
                "unique_customers": int(metrics["Unique Customers"]),
                "unique_products": int(metrics["Unique Products"]),
                "average_order_value": float(
                    metrics["Average Order Value"]
                )
            }
        }

    except (KeyError, ValueError, TypeError):

        raise HTTPException(
            status_code=500,
            detail="Invalid KPI data."
        )


# =====================================================
# PRODUCT INTELLIGENCE API
# =====================================================

@app.get("/api/products/top")
def get_top_products():

    df = load_csv(
        TOP_PRODUCTS_FILE,
        "Top products dataset not found."
    )

    df = df.sort_values(
        by="Revenue",
        ascending=False
    ).head(10)

    records = df.to_dict(orient="records")

    return {
        "success": True,
        "source": "Historical Online Retail II dataset",
        "currency": "GBP",
        "total_records": len(records),
        "data": records
    }


# =====================================================
# CUSTOMER INTELLIGENCE API
# =====================================================

@app.get("/api/customers/segments")
def get_customer_segments():

    df = load_csv(
        CUSTOMER_SEGMENTS_FILE,
        "Customer segmentation dataset not found."
    )

    records = df.to_dict(orient="records")

    return {
        "success": True,
        "source": "Historical Online Retail II customer RFM analysis",
        "total_segments": len(records),
        "data": records
    }


# =====================================================
# DEMAND FORECASTING APIs
# =====================================================

@app.get("/api/forecasting/models")
def get_forecasting_models():

    df = load_csv(
        MODEL_EVALUATION_FILE,
        "Forecast model evaluation dataset not found."
    )

    df = df.sort_values(
        by="MAE",
        ascending=True
    )

    records = df.to_dict(orient="records")

    return {
        "success": True,
        "source": "Historical rolling-origin model benchmark",
        "forecast_count_per_model": 27,
        "total_models": len(records),
        "data": records
    }


@app.get("/api/forecasting/predictions")
def get_demand_forecasts():

    df = load_csv(
        FORECAST_FILE,
        "Demand forecast dataset not found."
    )

    records = df.to_dict(orient="records")

    return {
        "success": True,
        "source": "Historical experimental demand forecasts",
        "forecast_period": "December 2011 to February 2012",
        "total_forecasts": len(records),
        "data": records
    }


@app.get("/api/forecasting/uncertainty")
def get_forecast_uncertainty():

    df = load_csv(
        UNCERTAINTY_FILE,
        "Forecast uncertainty dataset not found."
    )

    records = df.to_dict(orient="records")

    return {
        "success": True,
        "source": "Historical forecast error analysis",
        "uncertainty_note": (
            "Experimental ranges based on historical absolute errors. "
            "These are not calibrated prediction intervals."
        ),
        "total_records": len(records),
        "data": records
    }


@app.get("/api/forecasting/summary")
def get_forecasting_summary():

    models_df = load_csv(
        MODEL_EVALUATION_FILE,
        "Forecast model evaluation dataset not found."
    )

    forecasts_df = load_csv(
        FORECAST_FILE,
        "Demand forecast dataset not found."
    )

    uncertainty_df = load_csv(
        UNCERTAINTY_FILE,
        "Forecast uncertainty dataset not found."
    )

    best_model = models_df.loc[models_df["MAE"].idxmin()]

    return {
        "success": True,
        "source": "Historical Online Retail II forecasting experiment",
        "data": {
            "models_evaluated": int(len(models_df)),
            "forecasts_generated": int(len(forecasts_df)),
            "products_forecasted": int(
                forecasts_df["StockCode"].nunique()
            ),
            "best_model": str(best_model["Model"]),
            "best_model_mae": float(best_model["MAE"]),
            "best_model_rmse": float(best_model["RMSE"]),
            "best_model_mape": float(best_model["MAPE"]),
            "forecast_start": str(
                forecasts_df["Forecast_Month"].min()
            ),
            "forecast_end": str(
                forecasts_df["Forecast_Month"].max()
            ),
            "uncertainty_records": int(len(uncertainty_df))
        }
    }


# =====================================================
# INVENTORY INTELLIGENCE APIs
# =====================================================

@app.get("/api/inventory/summary")
def get_inventory_summary():

    df = load_csv(
        INVENTORY_FILE,
        "Inventory intelligence data not found."
    )

    return {
        "success": True,
        "source": "Historical demand with simulated inventory inputs",
        "data": {
            "products_monitored": int(len(df)),
            "total_current_stock": int(df["Current_Stock"].sum()),
            "total_recommended_order": int(
                df["Recommended_Order_Quantity"].sum()
            ),
            "high_risk_products": int(
                (df["Stockout_Risk"] == "High").sum()
            ),
            "urgent_actions": int(
                (df["Action_Priority"] == "Urgent").sum()
            )
        }
    }


@app.get("/api/inventory/products")
def get_inventory_products():

    df = load_csv(
        INVENTORY_FILE,
        "Inventory intelligence data not found."
    )

    return {
        "success": True,
        "source": "Historical demand with simulated inventory inputs",
        "total_records": int(len(df)),
        "data": df.to_dict(orient="records")
    }


@app.get("/api/inventory/actions")
def get_inventory_actions():

    df = load_csv(
        INVENTORY_FILE,
        "Inventory intelligence data not found."
    )

    columns = [
        "StockCode",
        "Stockout_Risk",
        "Inventory_Risk_Status",
        "Lead_Time_Stock_Deficit",
        "Action_Priority",
        "Recommended_Order_Quantity",
        "Recommended_Action"
    ]

    actions = df[columns].sort_values(
        by="Lead_Time_Stock_Deficit",
        ascending=False
    )

    return {
        "success": True,
        "total_actions": int(len(actions)),
        "data": actions.to_dict(orient="records")
    }


# =====================================================
# AI COPILOT - REQUEST MODELS
# =====================================================

class ChatMessage(BaseModel):

    role: str = Field(
        pattern="^(user|assistant)$"
    )

    content: str = Field(
        min_length=1,
        max_length=4000
    )


class CopilotRequest(BaseModel):

    question: str = Field(
        min_length=2,
        max_length=2000,
        description="Question asked by the user"
    )

    conversation_id: UUID | None = None

    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=20
    )


# =====================================================
# AI COPILOT - CREATE CONVERSATION
# =====================================================

@app.post("/api/copilot/conversations")
def create_conversation(
    db: Session = Depends(get_db)
):

    conversation = Conversation(
        title="New Conversation"
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return {
        "success": True,
        "conversation": {
            "id": str(conversation.id),
            "title": conversation.title,
            "created_at": conversation.created_at,
            "updated_at": conversation.updated_at
        }
    }


# =====================================================
# AI COPILOT - LIST CONVERSATIONS
# =====================================================

@app.get("/api/copilot/conversations")
def get_conversations(
    db: Session = Depends(get_db)
):

    conversations = (
        db.query(Conversation)
        .order_by(Conversation.updated_at.desc())
        .all()
    )

    return {
        "success": True,
        "total_conversations": len(conversations),
        "data": [
            {
                "id": str(conversation.id),
                "title": conversation.title,
                "created_at": conversation.created_at,
                "updated_at": conversation.updated_at,
                "message_count": len(conversation.messages)
            }
            for conversation in conversations
        ]
    }


# =====================================================
# AI COPILOT - GET CONVERSATION
# =====================================================

@app.get("/api/copilot/conversations/{conversation_id}")
def get_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db)
):

    conversation = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "success": True,
        "conversation": {
            "id": str(conversation.id),
            "title": conversation.title,
            "created_at": conversation.created_at,
            "updated_at": conversation.updated_at
        },
        "messages": [
            {
                "id": str(message.id),
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at
            }
            for message in conversation.messages
        ]
    }


# =====================================================
# AI COPILOT - DELETE CONVERSATION
# =====================================================

@app.delete("/api/copilot/conversations/{conversation_id}")
def delete_conversation(
    conversation_id: UUID,
    db: Session = Depends(get_db)
):

    conversation = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    db.delete(conversation)
    db.commit()

    return {
        "success": True,
        "message": "Conversation deleted successfully."
    }


# =====================================================
# AI COPILOT - GEMINI + PERSISTENT CHAT
# =====================================================

@app.post("/api/copilot/ask")
@limiter.limit("10/minute")
def copilot_ask(
    request: Request,
    copilot_request: CopilotRequest,
    db: Session = Depends(get_db)
):

    try:

        if copilot_request.conversation_id:

            conversation = (
                db.query(Conversation)
                .filter(
                    Conversation.id == copilot_request.conversation_id
                )
                .first()
            )

            if not conversation:
                raise HTTPException(
                    status_code=404,
                    detail="Conversation not found."
                )

            previous_messages = (
                db.query(Message)
                .filter(
                    Message.conversation_id == conversation.id
                )
                .order_by(Message.created_at.asc())
                .all()
            )

            history = [
                {
                    "role": message.role,
                    "content": message.content
                }
                for message in previous_messages
            ]

        else:

            conversation = Conversation(
                title=copilot_request.question[:60]
            )

            db.add(conversation)
            db.flush()

            history = [
                message.model_dump()
                for message in copilot_request.history
            ]

        answer = ask_gemini(
            copilot_request.question,
            history
        )

        if not conversation.messages:
            conversation.title = copilot_request.question[:60]

        user_message = Message(
            conversation_id=conversation.id,
            role="user",
            content=copilot_request.question
        )

        assistant_message = Message(
            conversation_id=conversation.id,
            role="assistant",
            content=answer
        )

        db.add(user_message)
        db.add(assistant_message)

        conversation.updated_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(conversation)

        return {
            "success": True,
            "question": copilot_request.question,
            "answer": answer,
            "conversation_id": str(conversation.id)
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=502,
            detail=(
                "The AI Copilot could not process your question. "
                "Please try again."
            )
        )
