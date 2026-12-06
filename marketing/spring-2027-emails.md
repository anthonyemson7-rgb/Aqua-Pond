# Aqua Pond: spring 2027 emails

*Drafted 6 December 2026 for the Spring Pond Start-Up 2027 campaign (see `spring-2027-campaign-plan.md`). Three emails from Anthony, to be sent through Brevo. Nothing has been set up or sent.*

**Before any of these go out:**
- **Who can be emailed.** Only past customers who've agreed to hear from you, or who are covered by the "soft opt-in" rule. That rule covers people you've done paid work for, who were given the chance to opt out at the time and in every email since. If you're not sure, check with me before the first send.
- **The offer.** You haven't chosen one yet, so there isn't one in these emails. Each email has a marked spot, **[OFFER LINE, optional]**, where one line can go if you pick one. Otherwise delete it.
- **Live pages.** The landing page (`/spring-pond-cleaning/`) and the guide (`/when-to-clean-pond-spring/`) are both linked from the emails and must be live first.
- **Name field.** `{{ contact.FIRSTNAME }}` is Brevo's first-name field. If a contact has no first name, Brevo can fall back to "there". Set this in the editor.
- **Unsubscribe link.** Brevo adds the unsubscribe link and your address in the footer. Keep both.

---

## Overview

| # | Send | Who gets it | Subject (first choice) | What it's for | Main button |
|---|---|---|---|---|---|
| 1 | Mon 1 Feb 2027 | Past customers from 2025–26 who aren't on a maintenance plan | Your pond's spring clean: the diary is open | Get past customers to pick a spring date before it goes public | Book my spring clean |
| 2 | Mon 1 Mar 2027 | The same list, minus anyone who has booked since email 1 | Is your pond ready for spring? | Help with a quick checklist, then ask them to book, and introduce maintenance | Get a quote for my pond |
| 3 | Mon 12 Apr 2027 | Only customers who had a spring clean this year (Feb–Apr 2027) | Keep it clear all summer | Turn spring cleans into monthly maintenance | Ask about maintenance |

Links include a tag (`utm_source=brevo&utm_medium=email&utm_campaign=spring2027`) so Google Analytics can show which bookings came from the emails.

---

## Email 1: spring diary now open

**Send:** Monday 1 February 2027, in the morning
**Who gets it:** past customers who had a clean in 2025 or 2026 and aren't on a maintenance plan
**What it's for:** past customers get first pick of spring dates, a week or two before the wider campaign

**Subject line options**
1. Your pond's spring clean: the diary is open
2. {{ contact.FIRSTNAME }}, want first pick of spring dates?
3. Spring pond cleans are booking now

**Preview text:** Past customers get first pick before we open dates to everyone else.

**Body**

> Hi {{ contact.FIRSTNAME }},
>
> It's nearly that time again. We've opened the diary for spring pond cleans, and I wanted to give our past customers first pick of the dates before we open them up to everyone else.
>
> Spring is the best time for a full clean. Winter leaves and silt come out before the water warms up and algae gets going, and the pump and filter get a proper check before the summer.
>
> Same as last time:
> - **Your fish are safe.** They go into aerated holding tanks while we work and come back in at the end.
> - **Done in a day.** Most cleans take half a day to a full day.
> - **Clear prices, agreed before we start.** Full cleans from £250 for a small pond, £350 medium and £600 large.
>
> [OFFER LINE, optional]
>
> If you'd like a date, reply to this email or tap the button. Send a recent photo of the pond if you can, and I'll confirm a price.
>
> **[Book my spring clean]** → `https://aquapond.co.uk/spring-pond-cleaning/?utm_source=brevo&utm_medium=email&utm_campaign=spring2027&utm_content=email1#quote`
>
> Or call me on 01525 552150.
>
> Thanks,
> Anthony
> Aqua Pond, Leighton Buzzard

**Notes**
- Replies to this email should reach you, so make sure the Brevo reply-to address is one you check.
- Anyone who books goes into ServiceM8 with the "Spring 2027" tag (see the plan, section 7) and is taken off the list for email 2.

---

## Email 2: is your pond ready for spring?

**Send:** Monday 1 March 2027
**Who gets it:** everyone who got email 1, minus anyone who has booked since. Leave out anyone who unsubscribed.
**What it's for:** a useful checklist first, then a nudge to book, plus a first mention of maintenance visits

**Subject line options**
1. Is your pond ready for spring?
2. 5 quick checks for your pond this spring
3. {{ contact.FIRSTNAME }}, how's the pond looking?

**Preview text:** Five quick checks you can do this weekend, and what to do if it needs more.

**Body**

> Hi {{ contact.FIRSTNAME }},
>
> March is when most ponds start waking up, so here are five quick checks you can do this weekend:
>
> 1. **Look at the bottom.** A thick layer of silt and dead leaves will feed algae as the water warms.
> 2. **Check the water.** Is it still murky or green after the winter?
> 3. **Listen to the pump.** Is it running, and is the flow as strong as it was?
> 4. **Look for blanket weed.** If it's already coming back, it'll get worse in summer.
> 5. **Look out for frogspawn.** If you have some, tell us when you book so we can plan around it.
>
> If two or more of those sound familiar, it's probably time for a full clean. We'll drain the pond, take out the silt, pressure wash the liner, check and clean the pump, filter and UV, and put your fish back once the water's ready.
>
> **[Get a quote for my pond]** → `https://aquapond.co.uk/spring-pond-cleaning/?utm_source=brevo&utm_medium=email&utm_campaign=spring2027&utm_content=email2#quote`
>
> More on timing and what to look for: [When to clean your pond in spring](https://aquapond.co.uk/when-to-clean-pond-spring/?utm_source=brevo&utm_medium=email&utm_campaign=spring2027&utm_content=email2-guide)
>
> **Want it kept clear after the clean?** We also do maintenance visits, usually monthly from February to December, at £125 to £165 a visit. Just ask when you book.
>
> [OFFER LINE, optional]
>
> Thanks,
> Anthony
> Aqua Pond · 01525 552150

**Notes**
- Only mention spring dates being nearly gone if that's actually true that week.

---

## Email 3: keep it clear all summer

**Send:** Monday 12 April 2027
**Who gets it:** only customers who had a spring clean between February and April 2027, minus anyone who has already signed up for maintenance
**What it's for:** turn a one-off spring clean into regular maintenance, aiming for 1 in 3 as the plan says

**Subject line options**
1. Keep it clear all summer
2. How's the pond doing since the clean?
3. {{ contact.FIRSTNAME }}, keeping your pond looking like this

**Preview text:** A quick check-in, and an easy way to stay on top of it until December.

**Body**

> Hi {{ contact.FIRSTNAME }},
>
> Thanks again for having us round for your spring clean. I hope the pond's settled in nicely. A little cloudiness in the first week or two is normal while the filter settles, and it should be clearing by now. If it isn't, reply and let me know.
>
> The hard part is keeping it like that once the sun comes out. That's what our maintenance visits are for:
>
> - **Regular visits**, usually monthly from February to December
> - **Pump, filter and UV kept working**, so problems get caught early
> - **Water tested** and the pond kept in balance through the summer
> - **£125 to £165 a visit**, depending on your pond
>
> As one of our regular customers put it: "I had my annual pond cleaning recently by Aqua Pond and was completely satisfied with the results as usual."
>
> [OFFER LINE, optional]
>
> If you'd like to keep the pond looking as it does now, reply to this email or tap below and I'll sort out a plan that suits you.
>
> **[Ask about maintenance]** → `https://aquapond.co.uk/pond-maintenance-services/?utm_source=brevo&utm_medium=email&utm_campaign=spring2027&utm_content=email3`
>
> Thanks,
> Anthony
> Aqua Pond · 01525 552150

**Notes**
- The quote is a real Google review from Brendan Spillane, already used on the website. Keep it word for word.
- If the plan's 1 in 3 target is reached early, there's no need for a reminder. If not, a short follow-up two weeks later to people who opened but didn't reply is fine. Ask me and I'll draft it.

---

## How the emails flow

```
[Past customers 2025–26, not on maintenance, agreed to emails]
        |
   Email 1 (1 Feb) --booked--> [Tag "Spring 2027" in ServiceM8, remove from list]
        |
     no booking
        |
   Email 2 (1 Mar) --booked--> [Tag "Spring 2027", remove from list]
        |
     no booking --> [End. They stay on the list for autumn emails]

[Everyone tagged "Spring 2027" whose clean is done, not on maintenance]
        |
   Email 3 (12 Apr) --signs up--> [Move to maintenance customers]
        |
     no reply --> [Optional short follow-up on 26 Apr, then end]
```

**Rules**
- **Leave out anyone who has unsubscribed, complained or asked not to be contacted.** Brevo does this automatically for unsubscribes.
- **Leave out maintenance customers from all three emails.** They're already on a plan.
- **Remove anyone who books after email 1 before email 2 goes out.** Then no one is asked to book a clean they've already booked.
- **If the diary fills up, pause email 2.** Not taking bookings is better than disappointing people.

---

## Simple tests in Brevo

1. **Email 1 subject line:** "Your pond's spring clean: the diary is open" against "{{ contact.FIRSTNAME }}, want first pick of spring dates?". Brevo can send each to a small slice of the list and the better one to the rest, but only if the list is over about 300. Below that, just pick one.
2. **Email 2 send time:** Monday morning against Saturday morning. Pond owners often look at their ponds at the weekend.
3. **Email 3 wording:** "reply to this email" against the button. Track which one brings in more maintenance sign-ups.

## What to track

| Measure | Rough target for a small, warm list | Where |
|---|---|---|
| Opens | Over 40% | Brevo |
| Clicks | Over 5% | Brevo |
| Spring cleans booked from emails 1 and 2 | Count of replies plus bookings marked `spring2027` | ServiceM8 plus Google Analytics |
| Maintenance sign-ups from email 3 | 1 in 3 spring clean customers | ServiceM8 |
| Unsubscribes | Under 1% | Brevo |

Check the numbers the day after each send and at the 22 March review in the plan.
