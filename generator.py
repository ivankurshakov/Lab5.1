import csv
import random

BRANDS = [
    "Toyota", "BMW", "Mercedes", "Audi", "Volkswagen",
    "Ford", "Chevrolet", "Honda", "Nissan", "Hyundai",
    "Kia", "Mazda", "Subaru", "Volvo", "Lexus",
]

MODELS = {
    "Toyota": ["Camry", "Corolla", "RAV4", "Highlander", "Prius"],
    "BMW": ["320i", "520i", "X5", "X3", "M3"],
    "Mercedes": ["C200", "E300", "GLE", "A180", "S500"],
    "Audi": ["A4", "A6", "Q5", "Q7", "TT"],
    "Volkswagen": ["Golf", "Passat", "Tiguan", "Polo", "Jetta"],
    "Ford": ["F-150", "Mustang", "Explorer", "Focus", "Escape"],
    "Chevrolet": ["Silverado", "Malibu", "Equinox", "Tahoe", "Camaro"],
    "Honda": ["Civic", "Accord", "CR-V", "Pilot", "HR-V"],
    "Nissan": ["Altima", "Sentra", "Rogue", "Pathfinder", "Murano"],
    "Hyundai": ["Elantra", "Sonata", "Tucson", "Santa Fe", "Kona"],
    "Kia": ["Sportage", "Sorento", "Rio", "Stinger", "Telluride"],
    "Mazda": ["Mazda3", "Mazda6", "CX-5", "CX-9", "MX-5"],
    "Subaru": ["Impreza", "Legacy", "Outback", "Forester", "WRX"],
    "Volvo": ["S60", "S90", "XC40", "XC60", "XC90"],
    "Lexus": ["IS300", "ES350", "RX350", "GX460", "LX570"],
}

COLORS = ["White", "Black", "Silver", "Red", "Blue", "Gray", "Green", "Orange", "Yellow", "Brown"]
FUEL_TYPES = ["Gasoline", "Diesel", "Electric", "Hybrid", "LPG"]


def _record(rid):
    brand = random.choice(BRANDS)
    return [
        rid,
        brand,
        random.choice(MODELS[brand]),
        random.randint(1990, 2024),
        random.randint(3000, 150000),
        random.randint(0, 300000),
        random.choice(COLORS),
        random.choices(FUEL_TYPES, weights=[50, 25, 10, 10, 5])[0],
    ]


def generate_data(target_gb=1.1):
    csv_file = "data.csv"
    target_bytes = target_gb * 1024 * 1024 * 1024
    header = ["id", "brand", "model", "year", "price", "mileage", "color", "fuel_type"]

    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        rid = 1
        while f.tell() < target_bytes:
            writer.writerow(_record(rid))
            rid += 1


if __name__ == "__main__":
    generate_data(1.1)
