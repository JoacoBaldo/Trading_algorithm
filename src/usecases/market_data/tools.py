from __future__ import annotations
import math
import datetime


def cyclic_datetime(dt: datetime.datetime) -> dict:

    month = dt.month
    month_angle = 2 * math.pi * (month / 12)
    month_sin = math.sin(month_angle)
    month_cos = math.cos(month_angle)

    day_of_year = dt.timetuple().tm_yday
    doy_angle = 2 * math.pi * (day_of_year / 365)
    doy_sin = math.sin(doy_angle)
    doy_cos = math.cos(doy_angle)

    return {
        "month_sin": month_sin,
        "month_cos": month_cos,
        "doy_sin": doy_sin,
        "doy_cos": doy_cos,
    }
