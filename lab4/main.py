def bmi(weight_kg: float, height_m: float) -> float:
    if weight_kg <= 0:
        raise ValueError("weight must be > 0")
    if height_m <= 0:
        raise ValueError("height must be > 0")
    return weight_kg / (height_m**2)


def bmi_category(weight_kg: float, height_m: float) -> str:
    value = bmi(weight_kg, height_m)
    if value < 18.5:
        return "underweight"
    if value < 25:
        return "normal"
    if value < 30:
        return "overweight"
    return "obesity"
