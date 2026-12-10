# Path of Exile 2: Item Pricing for Loot Filters

**Evaluate item prices across [the following categories](#evaluated-categories) against Divine Orbs, using data from *[poe.ninja](https://poe.ninja)*.**

This helps to create items tiers for **loot filter**.

![screenshot](chart_screenshot.png)

 ## How does it work? 

The script retrieves pricing data for the current trade league from *[poe.ninja](https://poe.ninja)*'s *[API](https://poe.ninja/docs/api)*.  
Prices are normalized to eliminiate the effects of market-wide price shifts.

During the league, the overall market price level will inflate. This means that looking at an item's displayed price on *[poe.ninja](https://poe.ninja)* or in the in-game *Currency Exchange* does not always give a good picture of its value compared to other items.

Prices are converted to Divine Orb values and then normalized using an arbitrary score of 1 million for the most expensive item. All other scores are calculated relative to it.

**The resulting score is not a Divine Orb price**. It represents the item's **relative market value** compared to other items in the dataset, independently of broad market-wide price changes.

### Evaluated categories

- Currency
- Fragments
- Abyss
- Lineage Support Gems
- Essences
- Soul Cores
- Idols
- Runes
- Ritual
- Expedition
- Delirium
- Breach
- Verisium