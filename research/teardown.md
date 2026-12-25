# Cars24 app teardown (Android, 26 Dec 2026)

App: Cars24 (`com.cars24.seller`, the one consumer app for buy, sell, loans and services). No other Cars24-group app
was installed on the phone (CarInfo and Vehicle Info, the apps Cars24 bought per RESEARCH.md, were not installed).
The app was already logged in to Aditya's account, so no login or OTP was needed. City: Gurgaon.
Browse only: I stopped at every step that would book, send, apply or pay. Sample car used for the sell flow:
2020 Maruti Suzuki Swift VXI petrol manual, HR-26, 40,000–50,000 km. That is a test entry, not Aditya's car.
No registration number was typed anywhere.

## Features and funnels found

Bottom tabs: Home, Activity, My garage, Showrooms, Explore. Profile icon (top right) opens the account menu.

| Area | What's there |
|---|---|
| Home › category tabs | All, Buy car, Sell car, Get loans, Challan, Car check, Insurance |
| Buy car | All / budget / mid-range / premium cars, explore by brand and body type, search, listing, car page (condition, inspection report, add-ons, features, seller), "Free chat with seller", loan eligibility |
| Sell car | Plate number entry, or brand → model → year → fuel → transmission → variant → state → RTO → kms wizard, instant "estimated price range", Book inspection, Scrap and earn, saved-estimate card on the Sell tab |
| Get loans | Used car loan, loan against car (Loans24, needs a plate number), personal loan, credit score, partner lenders |
| Challan | Plate number → challan details → pay |
| Car check | New car PDI, used car check, vehicle history, odometer fraud check, RTO check |
| Other services (home) | FASTag Manager, roadside assistance, warranty, trending new cars, "Let us find your match" quiz |
| Activity | Alerts / Appointments / Orders, filtered by All, Buy used car, Sell car, Loans, Inspection |
| My garage | Add vehicle by plate for insurance, challan and PUC reminders |
| Showrooms | Showrooms in your city, call, directions, view showroom |
| Explore | Buy used car, Sell car, Get loans, Car check editorial carousels |
| Profile | My garage, Support, My appointments / bookings / orders, explore links, news, blogs, partner links, logout |
| Help & Support | Buy used car, Sell car, Get loans, FASTag topics; each has WhatsApp chat and searchable FAQs |

Funnels walked: (1) sell: instant valuation (the idea's funnel, walked deepest), (2) buy: search to car page,
(3) help and support: sell FAQs, (4) activity and garage, (5) loans, (6) challan and car check, (7) account.

## Step table

| Funnel | Step | Screen file | Taps | Seconds (est.) | What slowed or confused a customer here |
|---|---|---|---|---|---|
| Map | Home | 01_home.png, 02_home_scroll.png, 03_home_scroll2.png | 0 | 10 | Nine services compete on one home screen. Selling is the third tab and the third section. |
| Sell | Sell car tab | 04_sell_tab.png | 1 | 3 | Plate number is the default input. A user who wants a quick price without sharing their plate has to spot the brand chips below it. |
| Sell | "4 easy steps" | 06_sell_4steps.png | 0 | 5 | Step 3 says "Get offers from 1,500+ dealers". Nothing says the offer can differ from the instant price. |
| Sell | Valuation entry | 07_sell_valuation_entry.png | 1 | 4 | Headline "Sell your car at the BEST PRICE!" with "Unlock your car's best price". Sets an anchor before any number appears. |
| Sell | Brand → model | 08_sell_model.png | 1 | 4 | Look-alike entries: "Swift Dzire" and "Dzire", "Wagon R 1.0" and "New Wagon-R". |
| Sell | Year, fuel, transmission | 09_sell_year.png, 10_sell_variant.png, 11_sell_variant_list.png | 3 | 8 | Three one-question screens in a row, each a single tap. Fine, but long. |
| Sell | Variant | 12_sell_variant_pick.png | 1 | 4 | Clear (top / mid / base labels). |
| Sell | State → RTO | 13_sell_state.png, 14_sell_rto_or_kms.png | 2 | 6 | The state list does not default to the app's own city (Gurgaon → Haryana is fifth). RTO is a separate screen. |
| Sell | Kms driven | 15_sell_kms.png | 1 | 3 | Last of 9 steps. **No question about condition, accidents, owner count or insurance**, though the help FAQ lists all of these as price factors. |
| Sell | Calculating | 16_sell_after_kms.png | 0 | 5 | Loading screen, ~5 s. |
| Sell | **Estimated price range** | 17_sell_price_range.png | 0 | 15 | Shows "₹4.05L – ₹4.48L", "Based on 247.9K similar cars sold successfully". No line says the range assumes perfect condition, what the inspection can deduct, or how long the quote holds. A plate placeholder "XX XX XX XXXX" sits on top though no plate was entered. |
| Sell | Price page scroll | 18_sell_price_scroll.png | 0 | 8 | "Best price guaranteed: over 1.5 lakh buyers bid on your car". Three different buyer counts across the app (1,500+ dealers, 1.5 lakh buyers, 20,000+ buyers). |
| Sell | Testimonials + FAQ | 19_sell_price_faq.png, 20_sell_faq_list.png, 21_sell_faq_open.png | 1 | 15 | Six FAQs on the price page: none asks why the final offer can be lower. The first answer promises "a great price on each car". |
| Sell | Book inspection (not tapped) | 17_sell_price_range.png | – | – | Next step books a home inspection. Stopped here per the browse-only rule. |
| Sell | Back out | 22_sell_back.png, 23_back_home.png | 11 | 15 | Back walks back through each of the 9 wizard steps before leaving the flow. |
| Sell | Saved estimate on Sell tab | 52_sell_saved_estimate.png | 1 | 3 | The estimate is remembered as "Looking for a better price? Book inspection now!", which frames the range as a floor to beat, not a ceiling. |
| Buy | Buy car tab | 25_buy_tab.png | 1 | 3 | Clear price-band cards. |
| Buy | Search "swift" | 26_buy_search.png | 2 | 6 | Suggestions are all "Buy used cars". Search offers no "Sell my Swift" or "Swift value". |
| Buy | Results | 27_buy_results.png | 1 | 5 | A seasonal banner fills a third of the screen. The first car starts at y≈1,420 px. |
| Buy | Car page | 28_buy_car_page.png, 29_buy_car_report.png, 30_buy_tabs.png | 1 | 10 | Seven section tabs; "Car condition" is hidden off-screen until you swipe the tab bar. |
| Buy | Car condition | 31_buy_condition.png | 1 | 5 | Good: tyre diagram, "300 parts checked by 3 automotive experts". |
| Buy | Inspection report | 32_buy_inspection_report.png | 1 | 10 | Opens an 18-page PDF in an external browser on an amazonaws.com URL. Leaves the app. |
| Buy | Features / seller | 33_buy_addons.png | 1 | 5 | Next step "Free chat with seller" sends a message: stopped. |
| Activity | Activity tab | 34_activity.png, 35_activity_sell.png | 2 | 5 | The valuation just done does not appear under Sell car › Alerts / Appointments / Orders. |
| Garage | My garage | 36_garage.png | 1 | 3 | Empty: the car valued two minutes earlier was not offered for the garage. Bottom nav disappears on this screen. |
| Showrooms | Showrooms | 37_showrooms.png | 1 | 4 | Distances disagree with the home screen (one showroom 2.2 km on home, 6.7 km here). Header says "200+ showrooms Pan India"; RESEARCH.md cites 50 hubs (Sep 2026). |
| Explore | Explore | 38_explore.png, 39_explore_sell.png | 2 | 6 | Editorial carousels that repeat Home. |
| Account | Profile | 40_account.png, 41_account_menu.png | 2 | 6 | Shows phone and "Customer" as name. No settings section beyond Edit profile and Logout. |
| Help | Help & Support | 42_support.png | 1 | 3 | Four topics, clear. |
| Help | Sell car FAQs | 43_support_sell.png | 1 | 5 | The first FAQs shown are about booking, not price. |
| Help | Search "price" | 44_support_price_search.png | 2 | 10 | **The answer exists here**: "the online valuation indicates the estimated range you can get for your car, considering it is in a picture-perfect condition". Four taps plus a typed search away from the valuation screen. |
| Help | More price FAQs | 45_support_price_how.png, 46_support_price_more.png | 0 | 20 | Lists the factors the final offer reflects (ownership count, insurance, mechanical and cosmetic condition, refurbishment needs, accessories, demand). Says a quote is valid for only 24 hours. Says the final offer depends on inspection findings and can be accepted or declined. |
| Loans | Get loans tab | 47_loans_tab.png | 1 | 3 | Clear. |
| Loans | Loan against car | 48_loan_against_car.png | 1 | 4 | Rebrands to "Loans24"; needs a plate number first: stopped. |
| Challan | Challan | 49_challan.png | 1 | 3 | Plate number first: stopped. |
| Car check | Car check | 50_car_check.png | 1 | 3 | "Used car check: 140+ point inspection", while buy listings say "300+ quality checks". |

Sell funnel to the price: 11 taps, about 60 seconds. That is fast. The gap is in what the price screen leaves out.

## Where customers drop

- **Sell:** the estimated price range screen (17_sell_price_range.png). It is the last screen before "Book inspection", and it gives a number with no condition caveat. A careful seller hesitates there. One who books anyway later meets a lower final offer they were never warned about.
- **Buy:** the inspection report step (32_buy_inspection_report.png), because it throws the buyer out of the app into an 18-page PDF.
- **Help:** the sell FAQ landing (43_support_sell.png). The price answer is there only if the customer thinks to search "price".
- **Activity / garage:** the empty Activity and garage (34–36). A seller who comes back to their valuation looks here first, but it only appears as a card on the Sell tab.
- **Loans and challan:** the plate-number gate on the first screen (48, 49). Customers unwilling to share their plate stop there.

## Friction points

1. **The instant price hides its own assumption.** 17_sell_price_range.png, 44_support_price_search.png. The valuation is shown as "₹4.05L – ₹4.48L, based on 247.9K similar cars sold". The only place the app says this assumes "picture-perfect condition" is a support FAQ, four taps and a typed search away. The seller anchors on ₹4.05L–4.48L. When the inspection offer comes in lower, it feels like a bait price, which matches the "online quote versus post-inspection offer" complaint theme in RESEARCH.md.
2. **The form never asks what the price depends on.** 15_sell_kms.png, 45_support_price_how.png. Nine steps ask brand, model, year, fuel, transmission, variant, state, RTO and kms. The FAQ says the final offer also reflects ownership count, insurance, mechanical and cosmetic condition, refurbishment needs and accessories. None of these is asked, so the drop at inspection is built into the flow. The seller is not told which of those factors would cost them money.
3. **The copy anchors high.** 07_sell_valuation_entry.png, 18_sell_price_scroll.png, 52_sell_saved_estimate.png. "Sell your car at the BEST PRICE!", "Unlock your car's best price", "Best price guaranteed", "Looking for a better price? Book inspection now!" All of it frames the estimate as a floor. The FAQ's honest version ("the final offer depends on inspection findings") sits in Support.
4. **Inconsistent numbers erode trust.** 06_sell_4steps.png, 18_sell_price_scroll.png, 45_support_price_how.png, 50_car_check.png, 37_showrooms.png. Buyers bidding are given as 1,500+ dealers, 1.5 lakh buyers and 20,000+ buyers. Inspection is given as 300+ and 140+ points. Showroom distances change between two screens. Each one is small, but a seller deciding whether to trust a price notices them.
5. **The valuation has no home.** 34_activity.png, 35_activity_sell.png, 36_garage.png. After a valuation, Activity › Sell car is empty and My garage is empty. The quote is valid for 24 hours (FAQ), but no screen shows that clock or the inputs behind the number. A seller cannot come back and compare it with the inspection offer.

## What the app does well

- The sell wizard is quick and needs no plate number: 11 single-tap screens to a price in about a minute, with chips that show every answer so far and a Back that keeps them.
- The buy side shows condition visually (tyre-life diagram, "300 parts checked by 3 automotive experts") and links a full inspection report to every listing. The same transparency, applied to the seller's price, would close the gap.
- Support FAQs are searchable and, once found, honest and specific about price factors, the 24-hour validity and the right to decline.

## Privacy

Every saved screen was looked at. Screens that show Aditya's phone number (40_account.png), his approximate
location via showroom distances (03_home_scroll2.png, 37_showrooms.png), third-party names (17_sell_price_range.png
"sold recently" cards, 33_buy_addons.png seller name, 19/20/21 testimonial name) or the phone's home screen (deleted)
stay in research/screens/, which is gitignored. Image-editing tools were not available in this unattended run, so
instead of cropping, only screens with nothing personal or third-party on them were copied whole to report/screens/:
06_sell_4steps, 10_sell_variant, 13_sell_state, 15_sell_kms, 18_sell_price_scroll, 31_buy_condition,
44_support_price_search, 45_support_price_how, 46_support_price_more, 50_car_check, 52_sell_saved_estimate.
Each was re-read before copying. The status bar on them shows only time, battery and generic notification icons.
52_sell_saved_estimate.png shows the same ₹4.05L–₹4.48L estimate as 17, so the deck can use it in place of 17.

Personal details removed: yes
