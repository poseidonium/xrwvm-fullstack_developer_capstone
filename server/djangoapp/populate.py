from .models import CarMake, CarModel


def initiate():
    cars = {
        'NISSAN': ['Pathfinder', 'Qashqai', 'XTRAIL'],
        'Mercedes': ['A-Class', 'C-Class', 'E-Class'],
        'Audi': ['A4', 'A5', 'A6'],
        'Kia': ['Sorrento', 'Carnival', 'Cerato'],
        'Toyota': ['Corolla', 'Camry', 'Kluger'],
    }

    dealer_id = 1
    for make, models in cars.items():
        car_make, _ = CarMake.objects.get_or_create(
            name=make,
            defaults={'description': f'{make} vehicles'}
        )
        for model in models:
            car_type = (
                'SEDAN' if model in ['Cerato', 'Corolla', 'Camry']
                else 'SUV'
            )
            CarModel.objects.get_or_create(
                car_make=car_make,
                name=model,
                defaults={
                    'dealer_id': dealer_id,
                    'type': car_type,
                    'year': 2023,
                }
            )
            dealer_id += 1
