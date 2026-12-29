**Bug fixed: a coupon no longer takes free shipping away.**

Orders from $50.00 ship free, but the shop looked at the amount *after* the discount. A coupon could push an order below the line, so the customer got a discount and lost it again on shipping. The shop now looks at the goods before the discount.

| Cart | Coupon | Before | Now |
|---|---|---|---|
| 1 kettle, 1 mug ($51.00) | `TEA10` | $50.90 | **$45.90** |

1. You press "Show the total", and the page asks the server.
2. [`total()`](shop/cart.py#L20) works out the goods, 5100, and the discount, 510.
3. **Changed:** it asks [`shipping_cost()`](shop/cart.py#L16) about 5100, no longer about 4590. That is over 5000, so shipping is free.

**The cause** was one argument, on [line 24](shop/cart.py#L24): `shipping_cost(goods - off)` is now `shipping_cost(goods)`.

**The other way** would be to keep the old rule and tell the customer that the coupon costs them free shipping. That is cheaper for the shop, but it makes a coupon feel like a trick. *(guess: the reason wasn't written down)*

**Is it safe?** I compared 1,000 carts, with and without a coupon, on the old and new code. 8 changed, all with a coupon, and each is $5.00 cheaper *(ran)*. The 6 tests pass, one of them new *(ran)*. **Not checked:** the page in a browser.

**Worth knowing:** the shop now pays for shipping on those orders.

**If you change it yourself:** the $50.00 line is [`FREE_SHIPPING_FROM`](shop/cart.py#L9). To go back to the amount after the discount, change line 24.

2 of 2 files explained. One is a test: `test_cart.py`.
