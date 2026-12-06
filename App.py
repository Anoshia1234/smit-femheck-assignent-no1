import json
from pathlib import Path

DATA_FILE = Path("sahulat_bookings.json")

# Service catalog with base PKR rates and min/max range factors
SERVICES: dict[str, dict[str, float]] = {
    "home cleaning": {"base_pkr": 2500, "min_factor": 0.90, "max_factor": 1.30},
    "ac repair": {"base_pkr": 3000, "min_factor": 0.85, "max_factor": 1.40},
    "tutoring": {"base_pkr": 1500, "min_factor": 1.00, "max_factor": 1.25},
    "health visit": {"base_pkr": 2000, "min_factor": 1.00, "max_factor": 1.30},
}


class SahulatEstimator:
    """Manages Sahulat booking estimates, validation, and JSON storage."""

    def __init__(self, filepath: Path = DATA_FILE) -> None:
        self.filepath = filepath
        self.records: list[dict] = self.load_data()

    def load_data(self) -> list[dict]:
        """Safely load saved estimates from JSON file."""
        if not self.filepath.exists():
            return []
        try:
            with self.filepath.open("r", encoding="utf-8") as file:
                data = json.load(file)
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError) as err:
            print(f"[Warning] Could not read saved file ({err}). Starting fresh.")
            return []

    def save_data(self) -> bool:
        """Persist current booking estimates to JSON file."""
        try:
            with self.filepath.open("w", encoding="utf-8") as file:
                json.dump(self.records, file, indent=2)
            return True
        except OSError as err:
            print(f"[Error] Could not save file: {err}")
            return False

    def calculate_estimate(self, service_name: str, cancel_hours: float) -> dict:
        """Calculate PKR price range and late-cancellation fee (<12h = 20% of base PKR)."""
        key = service_name.strip().lower()
        if key not in SERVICES:
            raise KeyError(f"Service '{service_name}' is not available.")

        hours = float(cancel_hours)
        if hours < 0:
            raise ValueError("Hours before cancellation cannot be negative.")

        info = SERVICES[key]
        base = int(info["base_pkr"])
        min_pkr = round(base * info["min_factor"])
        max_pkr = round(base * info["max_factor"])
        late_fee = round(base * 0.20) if hours < 12 else 0

        return {
            "service": key.title(),
            "base_pkr": base,
            "min_pkr": min_pkr,
            "max_pkr": max_pkr,
            "cancel_hours": hours,
            "late_fee_pkr": late_fee,
        }

    def add_record(self, service_name: str, cancel_hours: float) -> tuple[bool, str]:
        """Validate input, compute estimate, append to list, and save to JSON."""
        try:
            record = self.calculate_estimate(service_name, cancel_hours)
            self.records.append(record)
            if not self.save_data():
                return False, "Estimate computed, but saving to JSON failed."
            return True, (
                f"Saved -> {record['service']} | Range: PKR {record['min_pkr']}-{record['max_pkr']} "
                f"| Late Fee: PKR {record['late_fee_pkr']}"
            )
        except (KeyError, ValueError, TypeError) as err:
            return False, f"Invalid input: {err}"


def choose_track() -> bool:
    """Confirm selected track before launching the tool workflow."""
    while True:
        print("\n=== Sahulat Assignment: Choose a Track ===")
        print("1. Python Tool Track (Booking Cost & Cancellation Estimator)")
        print("2. Data Cleaning Track (Not implemented in this repo)")
        choice = input("Select track (1 or 2): ").strip()

        if choice == "1":
            print("Selected: Python Tool Track — Booking Cost Estimator.")
            return True
        if choice == "2":
            print("This repository implements Track 1 (Python Tool). Enter 1 to continue.")
        else:
            print("[Invalid Input] Please enter 1 or 2.")


def main() -> None:
    if not choose_track():
        return

    estimator = SahulatEstimator()

    while True:
        print("\n=== Sahulat Booking Cost Estimator ===")
        print("1. Add Booking Estimate")
        print("2. View Saved Estimates")
        print("3. Exit")
        option = input("Choose an option (1-3): ").strip()

        if option == "1":
            print("\nAvailable Services:", ", ".join(s.title() for s in SERVICES))
            service = input("Enter service name: ").strip()
            raw_hours = input("Enter hours before cancellation (e.g., 24 or 4): ").strip()
            try:
                hours = float(raw_hours)
            except ValueError:
                print("[Invalid Input] Please enter a valid number for hours.")
                continue

            ok, message = estimator.add_record(service, hours)
            print(message if ok else f"[Error] {message}")

        elif option == "2":
            if not estimator.records:
                print("\nNo saved estimates found yet.")
            else:
                print("\n--- Saved Sahulat Estimates ---")
                for idx, item in enumerate(estimator.records, start=1):
                    print(
                        f"{idx}. {item['service']} | Base: PKR {item['base_pkr']} | "
                        f"Range: PKR {item['min_pkr']}-{item['max_pkr']} | "
                        f"Notice: {item['cancel_hours']}h | Late Fee: PKR {item['late_fee_pkr']}"
                    )

        elif option == "3":
            estimator.save_data()
            print("Data saved to sahulat_bookings.json. Exiting!")
            break
        else:
            print("[Invalid Input] Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
