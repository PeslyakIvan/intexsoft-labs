import math


class AlertRule:
    def __init__(self, threshold, hysteresis=0.0):
        self.threshold = float(threshold)
        self.hysteresis = float(hysteresis)
        if math.isnan(self.threshold):
            raise ValueError("threshold must be a number")
        if math.isnan(self.hysteresis):
            raise ValueError("hysteresis must be a number")
        if self.hysteresis < 0:
            raise ValueError("hysteresis must not be negative")
        self.is_active = False

    def evaluate(self, value):
        value = float(value)
        if math.isnan(value):
            raise ValueError("value must be a number")
        if self.is_active:
            if value <= self.threshold - self.hysteresis:
                self.is_active = False
        else:
            if value > self.threshold:
                self.is_active = True
        return self.is_active

    def evaluate_series(self, values):
        results = []
        for value in values:
            results.append(self.evaluate(value))
        return results

    def reset(self):
        self.is_active = False
