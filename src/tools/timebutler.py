"""Helpers to interact with the Timebutler API and parse CSV responses."""

import os
import csv
import io
import requests
from dotenv import load_dotenv

load_dotenv()

TIMEBUTLER_API_KEY = os.getenv("TIMEBUTLER_API_KEY")


def parse_csv_text(csv_text: str):
    """
    Parse CSV text into a list of dictionaries using csv.DictReader.

    Args:
        csv_text: The CSV content as a string.

    Returns:
        A list of dicts (one per row). Returns an empty list on parse errors.
    """
    try:
        reader = csv.DictReader(io.StringIO(csv_text))
        return list(reader)
    except csv.Error:
        return []

def get_users():
    '''
    Get all users from Timebutler (returns CSV data)
    '''
    try:
        url = f"https://app.timebutler.com/api/v1/users?auth={TIMEBUTLER_API_KEY}"

        payload = {}
        headers = {}

        response = requests.request(
            "POST", url, headers=headers, data=payload, timeout=10
        )
        response.raise_for_status()  # Raise an exception for bad status codes

        # Parse CSV data
        return parse_csv_text(response.text)
    except requests.RequestException as exc:
        print(f"Error getting users from Timebutler: {exc}")
        return []
    

def get_holiday_holidayentitlement():
    '''
    Get holidayentitlement  (returns CSV data)
    '''
    try:
        url = f"https://app.timebutler.com/api/v1/holidayentitlement?auth={TIMEBUTLER_API_KEY}"

        payload = {}
        headers = {}

        response = requests.request(
            "POST", url, headers=headers, data=payload, timeout=10
        )
        response.raise_for_status()  # Raise an exception for bad status codes

        # Parse CSV data
        return parse_csv_text(response.text)
    except requests.RequestException as exc:
        print(f"Error getting holidayentitlement  from Timebutler: {exc}")
        return []


if __name__ == "__main__":
    users = get_users()
    print(users)
