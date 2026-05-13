import logging
import os
import requests
from typing import List
from pydantic import BaseModel, Field

from dapr_agents import tool, DurableAgent
from dapr_agents.llm import DaprChatClient

from dapr_agents.agents.configs import (
    AgentMemoryConfig,
    AgentPubSubConfig,
    AgentRegistryConfig,
    AgentStateConfig,
)
from dapr_agents.memory import ConversationDaprStateMemory
from dapr_agents.storage.daprstores.stateservice import StateStoreService
from dapr_agents.workflow.runners import AgentRunner


class ShipmentETAResult(BaseModel):
    shipment_id: str = Field(description="Tracking ID of shipment")
    weather_condition: str = Field(description="Weather summary")
    eta_status: str = Field(description="On time or delayed status")


class ShipmentETASchema(BaseModel):
    shipment_id: str = Field(description="Shipment tracking ID")
    latitude: float = Field(description="Delivery latitude")
    longitude: float = Field(description="Delivery longitude")


@tool(args_model=ShipmentETASchema)
def check_shipment_eta(shipment_id: str, latitude: float, longitude: float) -> List[ShipmentETAResult]:
    """Estimate shipment delay risk using weather conditions from Open-Meteo API."""

    url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={latitude}&longitude={longitude}&hourly=temperature_2m,precipitation"
    )

    response = requests.get(url, timeout=10)
    data = response.json()

    # Simple logic: if precipitation exists → delay risk
    precipitation = data["hourly"]["precipitation"][0]
    temp = data["hourly"]["temperature_2m"][0]

    if precipitation > 0:
        status = "DELAYED"
        condition = "Rain / adverse weather"
    else:
        status = "ON_TIME"
        condition = "Clear weather"

    return [
        ShipmentETAResult(
            shipment_id=shipment_id,
            weather_condition=f"{condition}, temp={temp}°C",
            eta_status=status
        )
    ]


def main() -> None:
    logging.basicConfig(level=logging.INFO)

    agent = DurableAgent(
        name="shipment-eta-agent",
        role="Logistics ETA Risk Analyst",
        goal="Predict shipment delay risk using real-time weather data.",
        instructions=[
            "Always use check_shipment_eta tool for shipment queries.",
            "Use weather data to decide if shipment is delayed or on time.",
        ],
        tools=[check_shipment_eta],
        llm=DaprChatClient(component_name="llm-provider"),
        memory=AgentMemoryConfig(
            store=ConversationDaprStateMemory(store_name="agent-workflow")
        ),
        state=AgentStateConfig(
            store=StateStoreService(store_name="agent-memory"),
        ),
        registry=AgentRegistryConfig(
            store=StateStoreService(store_name="agent-registry"),
        ),
        pubsub=AgentPubSubConfig(
            pubsub_name="agent-pubsub",
            agent_topic="events.shipment.requests",
            broadcast_topic="agents.broadcast",
        ),
    )

    runner = AgentRunner()
    try:
        runner.serve(agent, port=int(os.environ.get("APP_PORT", "8006")))
    finally:
        runner.shutdown()
        agent.stop()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass