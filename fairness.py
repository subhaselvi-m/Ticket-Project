def stabilize_price(predicted_fare, base_fare):
    max_price = base_fare * 1.5
    min_price = base_fare * 0.8

    if predicted_fare > max_price:
        return int(max_price)
    elif predicted_fare < min_price:
        return int(min_price)
    else:
        return predicted_fare
