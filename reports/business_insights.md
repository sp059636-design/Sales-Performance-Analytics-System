# Business Insights Report — Sales Performance Analytics System

All metrics below are computed directly from the validated dataset (`data/processed/superstore_cleaned.csv`, `9,993` order line items, `2015-01-03` to `2018-12-30`).

---

## 1. Executive KPI Summary

| KPI | Verified Value |
|---|---:|
| **Total Sales** | `$2,296,919.49` |
| **Total Profit** | `$286,409.08` |
| **Overall Profit Margin** | `12.47%` |
| **Total Unique Orders** | `5,009` |
| **Total Quantity Sold** | `37,871` units |
| **Average Order Value (AOV)** | `$458.56` |

---

## 2. Yearly & Monthly Sales Trends

- **Consistent Multi-Year Expansion**:
  - **2015**: `969` orders | `$483,966.13` sales | `$49,556.03` profit
  - **2016**: `1,038` orders | `$470,532.51` sales | `$61,618.60` profit
  - **2017**: `1,315` orders | `$609,205.60` sales | `$81,795.17` profit
  - **2018**: `1,687` orders | `$733,215.26` sales | `$93,439.27` profit
- **Strong Q4 Seasonality**: Peak monthly sales occurred in **November 2018** (`$118,447.83`), followed by **December 2017** (`$96,999.04`), **September 2018** (`$87,866.65`), and **December 2018** (`$83,829.32`).

---

## 3. Regional Performance

| Region | Sales (USD) | Profit (USD) | Units Sold |
|---|---:|---:|---:|
| **West** | `$725,457.82` | `$108,418.45` | `12,266` |
| **East** | `$678,499.87` | `$91,534.84` | `10,616` |
| **Central** | `$501,239.89` | `$39,706.36` | `8,780` |
| **South** | `$391,721.91` | `$46,749.43` | `6,209` |

- **West** and **East** together generate **61.1%** of total revenue (`$1.40M`) and **69.8%** of total profit.
- **State-Level Contrast**: **California** (`$457,687.63` sales, `$76,381.39` profit) and **New York** (`$310,876.27` sales, `$74,038.55` profit) are top profit engines, while **Texas** (`-$25,729.36` loss) and **Pennsylvania** (`-$15,559.96` loss) show heavy net losses driven by aggressive discounting.

---

## 4. Category & Sub-Category Profitability

| Category | Sales (USD) | Profit (USD) | Units Sold |
|---|---:|---:|---:|
| **Technology** | `$836,154.03` | `$145,454.95` | `6,939` |
| **Furniture** | `$741,718.42` | `$18,463.33` | `8,026` |
| **Office Supplies** | `$719,047.03` | `$122,490.80` | `22,906` |

- **High-Margin Winners**: **Copiers** (`$55,617.82` profit on `$149,528.03` sales), **Phones** (`$44,515.73` profit), and **Accessories** (`$41,936.64` profit) drive overall company profitability.
- **Margin Drains (Loss-Making Sub-Categories)**:
  - **Tables** (`Furniture`): `$206,965.53` sales, **`-$17,725.48` net loss** (average discount `26.1%`).
  - **Bookcases** (`Furniture`): `$114,880.00` sales, **`-$3,472.56` net loss** (average discount `21.1%`).
  - **Supplies** (`Office Supplies`): `$46,673.54` sales, **`-$1,189.10` net loss**.

---

## 5. Customer Segment & Top Products

- **Consumer** leads with `$1,161,401.35` in sales (`$134,119.21` profit), followed by **Corporate** (`$706,146.37` sales, `$91,979.13` profit) and **Home Office** (`$429,371.77` sales, `$60,310.74` profit).
- **Top Revenue Product**: `Canon imageCLASS 2200 Advanced Copier` (`$61,599.82` across `20` units), followed by `Fellowes PB500 Electric Punch Plastic Comb Binding Machine with Manual Bind` (`$27,453.38`) and `Cisco TelePresence System EX90 Videoconferencing Unit` (`$22,638.48`).

---

## 6. Actionable Business Recommendations

1. **Cap Discounts on Furniture (`Tables` & `Bookcases`)**: High discounting (`>20%`) turns high-shipping-weight furniture orders into consistent losses. Introducing a discount approval threshold (`<=15%`) can recover substantial margin.
2. **Audit Pricing & Freight in Texas and Pennsylvania**: Target loss-making discount tiers in `Central` (`Texas`) and `East` (`Pennsylvania`) where high revenue fails to translate into profit.
3. **Prepare Inventory & Campaigns for Sept–Dec**: Align promotional stock for high-margin `Technology` (`Copiers`, `Phones`, `Accessories`) ahead of Q4 demand spikes.
