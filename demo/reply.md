The shop had no way to give a discount. This commit adds a coupon box to the page and a small list of codes on the server. The page sends the typed code along with the cart. The server takes the discount off the goods, then works out shipping on what is left. A code that is unknown or out of date takes nothing off, and the page says it isn't valid.

**Before and after,** for one mug ($12.00) plus $5.00 shipping:

| Coupon typed | Before | After |
|---|---|---|
| none | $17.00 | $17.00 |
| `tea10` | no box to type it in | $15.80 |
| `SPRING50` (ended in 2020) | no box to type it in | $17.00 and "That coupon isn't valid." |

**The parts**

| File | Job in this change |
|---|---|
| [shop/coupons.py](shop/coupons.py) (new) | The codes, and the rules for when they count and what they take off |
| [shop/cart.py](shop/cart.py) | Puts the discount into the total |
| [shop/page.html](shop/page.html) | The coupon box and the "isn't valid" message |
| [shop/server.py](shop/server.py) | Passes the code from the request to the total |
| [test_cart.py](test_cart.py) | Three new tests, one updated |

## The flow: from the button to the total

One mug with `tea10`:

```
page: showTotal()      sends {"items": {"tea": 0, "mug": 1, "kettle": 0}, "coupon": "tea10"}
  -> server: do_POST() reads the code; a missing one becomes ""
    -> total()         goods = 1200 cents
       find_coupon()   "tea10" -> "TEA10" -> 10%, at most 600, until 2099-12-31
       discount()      120
       shipping_cost() gets 1200 - 120 = 1080 -> 500
  <- {"goods": 1200, "off": 120, "shipping": 500, "total": 1580, "coupon_ok": true}
page: "$15.80, shipping $5.00"
```

[`find_coupon()`](shop/coupons.py#L14) decides whether a code counts. It ignores capitals and spaces around the code. A coupon still works on its last day.

[`discount()`](shop/coupons.py#L19) decides how much comes off, in one line: `min(goods * percent // 100, up_to)`.

| Cart with `TEA10` | 10% of the goods | Limit | Taken off |
|---|---|---|---|
| 1 mug, 1200 | 120 | 600 | 120 |
| 2 kettles, 7800 | 780 | 600 | 600, the limit |

[`total()`](shop/cart.py#L20) combines everything. Its only callers are [`do_POST()`](shop/server.py#L16) and the tests. Its answer has two new fields: `off`, the discount, and `coupon_ok`, which is false only when a code was sent and did not count.

**The decision that matters: which amount earns free shipping?** The line is $50.00.

| | Good | Bad |
|---|---|---|
| **Chosen:** goods after the discount | The shop never gives a discount and free shipping on an order that pays less than $50 | A coupon can cost the customer their free shipping |
| **Alternative:** goods before the discount | A coupon always saves its full amount | The shop pays shipping on more orders |

A kettle and a mug cost $51.00 and ship free. With `TEA10` the goods drop to $45.90, shipping comes back, and the total is $50.90. The coupon saves 10 cents. The commit does not say whether this is intended. The alternative is easier to explain to a customer (*guess*).

**On the page,** [`showTotal()`](shop/page.html#L17) sends the box's text and adds the message when `coupon_ok` is false. It does not show the amount taken off, although the server sends it.

## Evidence

- **ran:** old and new servers, with the same 13 requests. Requests without a coupon cost the same as before. The old server ignored a coupon.
- **ran:** unknown, expired and 100,000-character codes take nothing off and are reported as not valid.
- **ran:** 3,374 carts with and without `TEA10`. It never made a cart dearer; the smallest saving was the 10 cents above.
- **ran:** all 5 tests pass on the new code, and the 2 old tests pass on the old code.
- **read:** everything about the page. I did not run its script or open it in a browser, so the page texts above come from the code and the server's answers.

**Not checked:** the page in a real browser, and other programs that may call `/api/total`.

## Worth knowing

- **A smaller percentage can make an order dearer** (*ran*). I tried a 5% code on the $51.00 cart: it came to $53.45. `TEA10` is safe because 10% of $50 equals the $5 shipping.
- **`"coupon": null` crashes the request** (*ran*). The connection closes without an answer; the old server answered normally. The page always sends text, so only another caller can hit this.
- **Only spaces in the box** gives "isn't valid" (*ran*), because `total()` checks the code before the spaces are removed.
- **Not in the commit message:** the button text changed from "Total" to "Show the total".
- **No test covers** shipping with a coupon, or the request and page.

Possible improvements, none made:

1. Decide the free-shipping rule and add a test for it. One line, plus the shipping you may pay on more orders.
2. Show the discount on the page. One line.
3. Treat `null` and spaces as "no code". One line in `total()`.

## If you change it yourself

- **Add, end or change a code:** [`COUPONS`](shop/coupons.py#L8). Write the code in capitals, or it will never match. Check codes under 10% against the free-shipping line first.
- **Give free shipping on the price before the discount:** in [`total()`](shop/cart.py#L20), pass `goods` instead of `goods - off` to `shipping_cost()`.
- **Change when a code counts,** such as a minimum order: [`find_coupon()`](shop/coupons.py#L14), which would also need the goods amount.
- **Change the message or show the discount:** [`showTotal()`](shop/page.html#L17).

5 of 5 files explained, 1 of them tests.
