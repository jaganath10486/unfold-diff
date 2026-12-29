## Customers can now use a coupon at checkout

**Summary.** The shop had no way to give a discount. The page now has a coupon field, and its code travels with the cart to the server. The server looks the code up, takes the discount off the goods, and says whether the code was valid. A coupon has a percentage, a highest amount and a last day. Carts without a coupon cost exactly what they did before. One result is probably not what you want: a coupon can take away free shipping.

| Cart | Coupon | Total before | Total now |
|---|---|---|---|
| 1 mug | none | $17.00 | $17.00 |
| 1 mug | `TEA10` | $17.00 | $15.80 |
| 2 kettles | `TEA10` | $78.00 | $72.00, the $6 limit applies |
| 1 mug | `SPRING50` (expired) | $17.00 | $17.00, with "That coupon isn't valid" |
| 1 kettle, 1 mug | `TEA10` | $51.00 | **$50.90**, see "Worth knowing" |

*(ran)*

| Part | Its job in this change |
|---|---|
| `coupons.py` (new) | Knows the coupons, checks a code, works out the discount |
| `cart.py` | Puts the discount into the total |
| `page.html` | Has the coupon field, and shows when a code isn't valid |
| `server.py` | Passes the code from the page to the cart |
| `test_cart.py` | Tests the percentage, the limit and an old coupon |

### The flow: you press "Show the total"

```
1 kettle + 1 mug, coupon "tea10"
   │
   ▼
showTotal()                        page       sends the cart, and now the code
   ▼
POST /api/total ─► total()         server
                     ├─ goods_cost()       5100
                     ├─ find_coupon()      "tea10" → TEA10, still valid        NEW
                     ├─ discount()         10% = 510, under the limit of 600   NEW
                     └─ shipping_cost()    4590 is under 5000, so 500
   ▼
"$50.90, shipping $5.00"
```

**1. [`showTotal()`](shop/page.html#L17) sends the code along.** An empty field is sent as empty text, which means "no coupon".

**2. [`total()`](shop/cart.py#L20) puts the price together.** It is the only place that knows the order: goods, then discount, then shipping.

**3. [`find_coupon()`](shop/coupons.py#L14) decides whether a code counts.** Spaces and small letters don't matter. An unknown code and an expired one get the same answer, so the page can't say which it was.

**4. [`discount()`](shop/coupons.py#L19) works out the amount** in one line:

`return min(goods * coupon.percent // 100, coupon.up_to) if coupon else 0`

| Goods | Coupon | 10% | Limit | Gives |
|---|---|---|---|---|
| 1200 | `TEA10` | 120 | 600 | `120` |
| 7800 | `TEA10` | 780 | 600 | `600`, the limit wins |
| 1200 | none | | | `0` |

Money is whole cents, and `//` rounds down, so the shop never gives away part of a cent too much.

**The decision: who works out the discount?** *(guess: the reason wasn't written down)*

| | Chosen: the server | Alternative: the page |
|---|---|---|
| Good | A customer can't change the discount, and the codes stay secret | Instant, without a request |
| Bad | Needs a request for each new total | Anyone could read every code in the page |

### Is it safe?

| Checked | Result |
|---|---|
| 1,000 different carts without a coupon, old and new code | All 1,000 cost the same *(ran)* |
| The same carts with `TEA10` | None costs more than without it *(ran)* |
| Code with spaces, unknown code, expired code | Handled *(ran)* |
| A request where the coupon is `null` | **Worse than before:** the server fails without an answer. The page never sends this *(ran)* |
| The tests, 3 of them new | All 5 pass *(ran)* |

**Not checked:** the page in a browser.

### Worth knowing

- **A coupon can cost you free shipping.** Shipping is worked out *after* the discount. A cart of $51.00 ships free, but with `TEA10` it falls to $45.90 and pays $5.00. The customer saves 10 cents *(ran)*.
- **A smaller coupon could even raise the price.** With 5% off, the same cart costs $53.45 *(ran)*. No such coupon exists today.
- **A coupon field with only a space** says the coupon isn't valid.
- **Changed without being asked:** the button now says "Show the total" in place of "Total".

### If you change it yourself

| You want to | Go to |
|---|---|
| Add a coupon | [`COUPONS`](shop/coupons.py#L8) |
| Add a rule, such as a smallest order | [`find_coupon()`](shop/coupons.py#L14). It would also need the cost of the goods |
| Change the order of discount and shipping | [`total()`](shop/cart.py#L20) |

### What would make it better

1. **Work out shipping before the discount,** if a coupon shouldn't take free shipping away. One word in `total()`.
2. **Say why a code isn't valid.** `find_coupon()` would have to return the reason.

5 of 5 files explained. One is a test.
