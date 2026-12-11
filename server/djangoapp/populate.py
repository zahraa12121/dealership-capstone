import json
from pathlib import Path
from django.db import transaction
from djangoapp.models import CarMake, CarModel


@transaction.atomic
def initiate():
    data_file = Path(__file__).resolve().parent.parent / "database" / "data" / "car_records.json"

    with open(data_file, encoding="utf-8") as file:
        data = json.load(file)

    cars = data.get("cars", [])
    type_mapping = {
        "sedan": "SEDAN",
        "suv": "SUV",
        "wagon": "WAGON",
        "coupe": "COUPE",
        "hatchback": "HATCHBACK",
        "convertible": "CONVERTIBLE",
        "truck": "TRUCK",
        "van": "VAN",
    }

    added = 0

    for car in cars:
        make_name = car.get("make", "").strip()
        model_name = car.get("model", "").strip()

        if not make_name or not model_name:
            continue

        make, _ = CarMake.objects.get_or_create(name=make_name)

        body_type = type_mapping.get(
            str(car.get("bodyType", "Sedan")).lower(),
            "SEDAN"
        )

        _, created = CarModel.objects.get_or_create(
            name=model_name,
            car_make=make,
            type=body_type,
            year=int(car.get("year", 2023))
        )

        if created:
            added += 1

    print(f"Car data loaded successfully. New models added: {added}")
    print(f"Total makes: {CarMake.objects.count()}")
    print(f"Total models: {CarModel.objects.count()}")
