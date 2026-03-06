# model.py
import random

def predict_fare(base_fare, demand_factor, season):
    """
    base_fare      : int  (bus/train/flight base price)
    demand_factor  : float (0.8 – 1.5 range)
    season         : str  ("normal", "festival", "peak")

    returns        : int (final fare)
    """

    # season multiplier
    if season == "festival":
        season_multiplier = 1.3
    elif season == "peak":
        season_multiplier = 1.5
    else:
        season_multiplier = 1.0

    # calculate fare
    fare = base_fare * demand_factor * season_multiplier

    # minimum & rounding
    if fare < base_fare:
        fare = base_fare

    return int(round(fare))
