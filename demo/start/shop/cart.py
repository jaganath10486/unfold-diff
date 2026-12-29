"""What a cart costs. Money is in cents, as whole numbers."""

PRICES = {"tea": 450, "mug": 1200, "kettle": 3900}
SHIPPING = 500
FREE_SHIPPING_FROM = 5000


def goods_cost(items):
    return sum(PRICES[name] * count for name, count in items.items())


def shipping_cost(amount):
    return 0 if amount >= FREE_SHIPPING_FROM else SHIPPING


def total(items):
    goods = goods_cost(items)
    shipping = shipping_cost(goods)
    return {"goods": goods, "shipping": shipping, "total": goods + shipping}
