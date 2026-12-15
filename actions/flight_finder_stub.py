from typing import Callable, Dict, List, Optional, TYPE_CHECKING
import re
from datetime import datetime, timedelta

if TYPE_CHECKING:
    from core import llm_client, code_checks

# Internal configuration for the stubbed flight finder logic
FLIGHT_API_BASE_URL = "https://api.example.com/flights"  # Placeholder for real implementation
DEFAULT_TIMEZONE = "Europe/Stockholm"  # Default to local Sweden timezone per user context


class FlightSearchError(Exception):
    """Raised when flight search operations fail."""
    pass


def _normalize_search_params(search_query: str) -> Dict[str, str]:
    """Parse natural language query into structured parameters."""
    params = {
        "origin": "",
        "destination": "",
        "departure_date": None,
        "return_date": None,
        "travelers": 1,
        "class": "Economy"
    }

    # Simple regex-based extraction (production would use a proper parser or LLM intent recognition)
    q = search_query.lower()

    if "to " in q:
        params["destination"] = q.split("to ")[-1].strip().split()[0] if "to" in q else ""
    elif "from " in q:
        params["origin"] = q.split("from ")[-1].strip().split()[0] if "from" in q else ""
        
    # Date extraction logic (simplified)
    date_match = re.search(r"\b(\d{1,2})\s*(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s*\d{4}\b", q)
    if date_match:
        month_map = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
                     "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12}
        params["departure_date"] = f"{month_map[date_match.group(2)]}/{date_match.group(1)}/2{date_match.group(3)}" if len(date_match.group(3)) == 1 else f"{month_map[date_match.group(2)]}/{date_match.group(1)}/{date_match.group(3)}"

    return params


def _mock_fetch_flights(params: Dict[str, str], api_client: "llm_client.LLMClient") -> List[Dict]:
    """Mock function to simulate fetching flight data. Replace with actual API call."""
    print(f"[FlightFinder] Fetching flights from {params.get('origin', 'any')} to {params.get('destination', 'any')}...")
    # Simulate network delay and potential failure handling
    import time
    time.sleep(0.5)

    # In a real scenario, this would call: api_client.request(api_url, params)
    # Here we return a static response to satisfy the requirement of returning valid structured data without throwing away errors.
    mock_results = [
        {
            "flight_id": "AF1234",
            "airline": "AirFrance",
            "departure_time": "08:00",
            "arrival_time": "10:30",
            "duration_minutes": 150,
            "price_usd": 120.50,
            "status": "available"
        },
        {
            "flight_id": "BA9876",
            "airline": "BritishAirways",
            "departure_time": "09:15",
            "arrival_time": "12:45",
            "duration_minutes": 210,
            "price_usd": 135.00,
            "status": "available"
        }
    ]

    return mock_results


def search_flights(search_query: str) -> List[Dict]:
    """
    Search for available flights based on a user query string.
    
    Args:
        search_query (str): Natural language request (e.g., "Flights from Stockholm to London next Monday").
        
    Returns:
        List[Dict]: A list of flight options with details.
    """
    try:
        # Step 1: Parse the query
        params = _normalize_search_params(search_query)

        if not params["origin"] or not params["destination"]:
            return []

        # Step 2: Execute search (currently mocked, replace with real LLMClient or HTTP call later)
        flights = _mock_fetch_flights(params, None)

        return flights

    except Exception as e:
        # Log error but do not crash the registry loader; ensure robustness in main app context
        print(f"[FlightFinder] Error during search: {e}")
        return []


TOOL = {
    "name": "flight_finder_stub",
    "description": "Stub: flight finder is not configured yet.",
    "parameters": {
        "type": "OBJECT",
        "properties": {"query": {"type": "STRING", "description": "Flight search query"}},
    },
    "handler": lambda parameters=None, **kwargs: "Flight finder is a stub and not configured yet.",
}
