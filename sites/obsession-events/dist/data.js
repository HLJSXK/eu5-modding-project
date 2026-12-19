window.SOL_OBSESSION_EVENTS_DATA = {
  "events": [
    {
      "id": "sol_obs_dhe.1",
      "namespace": "sol_obs_dhe",
      "category": "historical_dhe",
      "game_category": "",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_dhe.1.title",
        "raw_zh": "教皇\\\"洗礼咖啡\\\"",
        "zh": "教皇\"洗礼咖啡\"",
        "raw_en": "The Baptism of Coffee",
        "en": "The Baptism of Coffee"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_dhe.1.desc",
            "raw_zh": "黎凡特沿岸的居民早就有饮用咖啡的习惯。随着商人把咖啡和香料一起运往西方，饮用咖啡的风气从地中海沿岸的港口传到了欧洲各地的天主教城镇。\\n\\n一些神职人员认为，这种习俗与穆斯林社会关系密切，信徒不宜仿效。争论已经传到教廷，欧洲各地的主教都在等待罗马对信徒日常饮用咖啡的做法作出裁决。",
            "zh": "黎凡特沿岸的居民早就有饮用咖啡的习惯。随着商人把咖啡和香料一起运往西方，饮用咖啡的风气从地中海沿岸的港口传到了欧洲各地的天主教城镇。\\n\\n一些神职人员认为，这种习俗与穆斯林社会关系密切，信徒不宜仿效。争论已经传到教廷，欧洲各地的主教都在等待罗马对信徒日常饮用咖啡的做法作出裁决。",
            "raw_en": "Coffee has long been familiar in the ports of the Levant. As merchants carry it westward with their cargoes of spices, the custom of drinking it has spread from the Mediterranean seaports to the towns of Catholic Europe.\\n\\nSome members of the clergy have taken exception to a custom so closely associated with the Muslim world. Their objections have reached the Holy See, and bishops across Europe now look to Rome for a ruling on the place of coffee in the daily lives of the faithful.",
            "en": "Coffee has long been familiar in the ports of the Levant. As merchants carry it westward with their cargoes of spices, the custom of drinking it has spread from the Mediterranean seaports to the towns of Catholic Europe.\\n\\nSome members of the clergy have taken exception to a custom so closely associated with the Muslim world. Their objections have reached the Holy See, and bishops across Europe now look to Rome for a ruling on the place of coffee in the daily lives of the faithful."
          },
          "condition": ""
        }
      ],
      "historical_info": {
        "key": "sol_obs_dhe.1.historical_info",
        "raw_zh": "后世流传着教皇克雷芒八世在1600年前后品尝并认可咖啡的故事。这一说法缺乏可靠记载，但咖啡确实经由与奥斯曼世界的贸易进入了欧洲。",
        "zh": "后世流传着教皇克雷芒八世在1600年前后品尝并认可咖啡的故事。这一说法缺乏可靠记载，但咖啡确实经由与奥斯曼世界的贸易进入了欧洲。",
        "raw_en": "A later tradition credits Pope Clement VIII with tasting and approving coffee around 1600. The story is poorly documented, but coffee did reach Europe through trade with the Ottoman world.",
        "en": "A later tradition credits Pope Clement VIII with tasting and approving coffee around 1600. The story is poorly documented, but coffee did reach Europe through trade with the Ottoman world."
      },
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/icons/trade_goods/illustrations/icon_goods_coffee.dds",
      "illustration": "",
      "dynamic_historical_event": {
        "tags": [
          "PAP"
        ],
        "from": "1400.1.1",
        "to": "1836.1.1",
        "monthly_chance": "5"
      },
      "firing_sources": [
        {
          "kind": "dhe",
          "chain": [
            "dynamic_historical_event"
          ],
          "guards": [],
          "dispatch": "dynamic_historical_event = {\n    tag = PAP\n    from = 1400.1.1\n    to = 1836.1.1\n    monthly_chance = 5\n}",
          "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
          "line_number": 12
        }
      ],
      "raw": "sol_obs_dhe.1 = {\n    type = country_event\n    title = sol_obs_dhe.1.title\n    desc = sol_obs_dhe.1.desc\n    historical_info = sol_obs_dhe.1.historical_info\n    outcome = neutral\n    fire_only_once = yes\n    image = \"gfx/interface/icons/trade_goods/illustrations/icon_goods_coffee.dds\"\n    dynamic_historical_event = {\n        tag = PAP\n        from = 1400.1.1\n        to = 1836.1.1\n        monthly_chance = 5\n    }\n    trigger = {\n        NOT = { has_variable = sol_obs_outcome_coffee }\n        OR = {\n            location:rome = {\n                market ?= {\n                    OR = { is_produced_in_market = goods:coffee is_traded_in_market = goods:coffee }\n                }\n            }\n            any_country = {\n                religion = religion:catholic\n                capital ?= { continent = continent:europe }\n                sol_obs_hot20_coffee > 0\n            }\n        }\n        any_country = {\n            NOT = { religion.group = religion_group:christian }\n            OR = {\n                sol_obs_hot20_coffee > 0\n                var:sol_obs_outcome_coffee ?= 1\n            }\n        }\n    }\n    option = {\n        name = sol_obs_dhe.1.a\n        historical_option = yes\n        ai_will_select = { value = 75 }\n        sol_obs_shift_catholic_coffee_stance = { value = 25 }\n        unlock_estate_privilege_effect = { type = sol_obs_blessed_beverage }\n    }\n    option = {\n        name = sol_obs_dhe.1.b\n        ai_will_select = { value = 25 }\n        sol_obs_shift_catholic_coffee_stance = { value = -25 }\n        unlock_estate_privilege_effect = { type = sol_obs_infidel_drink_ban }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_dhe.1.a\n    historical_option = yes\n    ai_will_select = { value = 75 }\n    sol_obs_shift_catholic_coffee_stance = { value = 25 }\n    unlock_estate_privilege_effect = { type = sol_obs_blessed_beverage }\n}",
          "name": {
            "key": "sol_obs_dhe.1.a",
            "raw_zh": "这么好喝的东西，禁了太可惜。",
            "zh": "这么好喝的东西，禁了太可惜。",
            "raw_en": "This is too good to give up.",
            "en": "This is too good to give up."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 75 }",
            "base": "75",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_shift_catholic_coffee_stance",
              "raw": "sol_obs_shift_catholic_coffee_stance = { value = 25 }",
              "value": "25",
              "amount": "25",
              "target": "",
              "summary": {
                "zh": "尚未形成咖啡风尚的天主教国家对咖啡的态度提高 25",
                "en": "Increase coffee stance by 25 in Catholic countries where the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_shift_catholic_coffee_stance",
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_shift_catholic_coffee_stance_tt",
                "raw_zh": "尚未形成咖啡风尚的天主教国家对咖啡的态度提高 $VALUE|0Y$",
                "zh": "尚未形成咖啡风尚的天主教国家对咖啡的态度提高 $VALUE|0Y$",
                "raw_en": "Increase coffee stance by $VALUE|0Y$ in Catholic countries where the fashion is unsettled",
                "en": "Increase coffee stance by $VALUE|0Y$ in Catholic countries where the fashion is unsettled"
              }
            },
            {
              "action": "unlock_estate_privilege_effect",
              "raw": "unlock_estate_privilege_effect = { type = sol_obs_blessed_beverage }",
              "value": "",
              "amount": "",
              "target": "sol_obs_blessed_beverage",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_estate_privilege_effect",
                  "key": "sol_obs_blessed_beverage",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": true,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.1.b\n    ai_will_select = { value = 25 }\n    sol_obs_shift_catholic_coffee_stance = { value = -25 }\n    unlock_estate_privilege_effect = { type = sol_obs_infidel_drink_ban }\n}",
          "name": {
            "key": "sol_obs_dhe.1.b",
            "raw_zh": "告诫信徒不要饮用咖啡。",
            "zh": "告诫信徒不要饮用咖啡。",
            "raw_en": "Tell the faithful to abstain.",
            "en": "Tell the faithful to abstain."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 25 }",
            "base": "25",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_shift_catholic_coffee_stance",
              "raw": "sol_obs_shift_catholic_coffee_stance = { value = -25 }",
              "value": "-25",
              "amount": "-25",
              "target": "",
              "summary": {
                "zh": "尚未形成咖啡风尚的天主教国家对咖啡的态度降低 25",
                "en": "Decrease coffee stance by 25 in Catholic countries where the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_shift_catholic_coffee_stance",
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_shift_catholic_coffee_stance_tt_neg",
                "raw_zh": "尚未形成咖啡风尚的天主教国家对咖啡的态度降低 $VALUE|0Y$",
                "zh": "尚未形成咖啡风尚的天主教国家对咖啡的态度降低 $VALUE|0Y$",
                "raw_en": "Decrease coffee stance by $VALUE|0Y$ in Catholic countries where the fashion is unsettled",
                "en": "Decrease coffee stance by $VALUE|0Y$ in Catholic countries where the fashion is unsettled"
              }
            },
            {
              "action": "unlock_estate_privilege_effect",
              "raw": "unlock_estate_privilege_effect = { type = sol_obs_infidel_drink_ban }",
              "value": "",
              "amount": "",
              "target": "sol_obs_infidel_drink_ban",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_estate_privilege_effect",
                  "key": "sol_obs_infidel_drink_ban",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "咖啡结局尚未确定",
          "en": "coffee outcome unsettled"
        },
        {
          "zh": "(罗马 (市场 ((市场生产 = 咖啡 或 市场交易 = 咖啡))) 或 存在国家 (宗教 = 天主教 · 首都 (大洲 = 欧洲) · 咖啡热度 ≥20 的地点数 > 0))",
          "en": "(location:rome (market ((is produced in market = goods:coffee or is traded in market = goods:coffee))) or any country (religion = religion:catholic · capital (continent = continent:europe) · coffee locations at heat ≥20 > 0))"
        },
        {
          "zh": "存在国家 (非(宗教组 = 基督教) · (咖啡热度 ≥20 的地点数 > 0 或 咖啡结局 ?= 痴迷))",
          "en": "any country (not (religion.group = religion group:christian) · (coffee locations at heat ≥20 > 0 or coffee outcome ?= Obsession))"
        }
      ],
      "immediate_effects": [],
      "after_effects": [],
      "trigger": "trigger = {\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    OR = {\n        location:rome = {\n            market ?= {\n                OR = { is_produced_in_market = goods:coffee is_traded_in_market = goods:coffee }\n            }\n        }\n        any_country = {\n            religion = religion:catholic\n            capital ?= { continent = continent:europe }\n            sol_obs_hot20_coffee > 0\n        }\n    }\n    any_country = {\n        NOT = { religion.group = religion_group:christian }\n        OR = {\n            sol_obs_hot20_coffee > 0\n            var:sol_obs_outcome_coffee ?= 1\n        }\n    }\n}",
      "immediate": "",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": true,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
      "line_number": 4
    },
    {
      "id": "sol_obs_dhe.2",
      "namespace": "sol_obs_dhe",
      "category": "historical_dhe",
      "game_category": "",
      "commodity": "shared",
      "goods": [
        "coffee",
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_dhe.2.title",
        "raw_zh": "铁血苏丹的双重禁令",
        "zh": "铁血苏丹的双重禁令",
        "raw_en": "The Iron Ban on Coffeehouses and Smoke",
        "en": "The Iron Ban on Coffeehouses and Smoke"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_dhe.2.desc",
            "raw_zh": "从帝国首都到奥斯曼各省的城镇，咖啡馆已经成为市民和军人聚会的地方。手工业者和商人在这里同耶尼切里近卫军士兵一起喝咖啡、抽烟，听他们谈论前线的战况和各地驻军的处境。\\n\\n过去只在军营里引起争执的欠饷问题，如今在市场上也引发了激烈的议论。据宫廷收到的报告，首都居民对负责发放军饷的大臣越来越不满。",
            "zh": "从帝国首都到奥斯曼各省的城镇，咖啡馆已经成为市民和军人聚会的地方。手工业者和商人在这里同耶尼切里近卫军士兵一起喝咖啡、抽烟，听他们谈论前线的战况和各地驻军的处境。\\n\\n过去只在军营里引起争执的欠饷问题，如今在市场上也引发了激烈的议论。据宫廷收到的报告，首都居民对负责发放军饷的大臣越来越不满。",
            "raw_en": "Coffeehouses have spread from the imperial capital to towns throughout the Ottoman provinces. Artisans and merchants gather there to drink coffee and smoke tobacco in the company of Janissaries, who bring news of the campaigns and of conditions in the garrisons.\\n\\nDisputes over arrears of pay, once confined to the barracks, now stir debate in the markets. Reports reaching the palace speak of growing resentment among the people of the capital against the ministers charged with paying the troops.",
            "en": "Coffeehouses have spread from the imperial capital to towns throughout the Ottoman provinces. Artisans and merchants gather there to drink coffee and smoke tobacco in the company of Janissaries, who bring news of the campaigns and of conditions in the garrisons.\\n\\nDisputes over arrears of pay, once confined to the barracks, now stir debate in the markets. Reports reaching the palace speak of growing resentment among the people of the capital against the ministers charged with paying the troops."
          },
          "condition": ""
        }
      ],
      "historical_info": {
        "key": "sol_obs_dhe.2.historical_info",
        "raw_zh": "17世纪，奥斯曼苏丹穆拉德四世曾严禁咖啡和烟草。此后，统治者在维持地方秩序和获取税收之间反复权衡，政策也随之改变。",
        "zh": "17世纪，奥斯曼苏丹穆拉德四世曾严禁咖啡和烟草。此后，统治者在维持地方秩序和获取税收之间反复权衡，政策也随之改变。",
        "raw_en": "Sultan Murad IV imposed severe bans on coffee and tobacco during his reign in the seventeenth century. Ottoman policy changed over time as rulers weighed public order against the revenue these goods could bring.",
        "en": "Sultan Murad IV imposed severe bans on coffee and tobacco during his reign in the seventeenth century. Ottoman policy changed over time as rulers weighed public order against the revenue these goods could bring."
      },
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/icons/trade_goods/illustrations/icon_goods_coffee.dds",
      "illustration": "",
      "dynamic_historical_event": {
        "tags": [
          "TUR"
        ],
        "from": "1450.1.1",
        "to": "1836.1.1",
        "monthly_chance": "5"
      },
      "firing_sources": [
        {
          "kind": "dhe",
          "chain": [
            "dynamic_historical_event"
          ],
          "guards": [],
          "dispatch": "dynamic_historical_event = {\n    tag = TUR\n    from = 1450.1.1\n    to = 1836.1.1\n    monthly_chance = 5\n}",
          "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
          "line_number": 63
        }
      ],
      "raw": "sol_obs_dhe.2 = {\n    type = country_event\n    title = sol_obs_dhe.2.title\n    desc = sol_obs_dhe.2.desc\n    historical_info = sol_obs_dhe.2.historical_info\n    outcome = neutral\n    fire_only_once = yes\n    image = \"gfx/interface/icons/trade_goods/illustrations/icon_goods_coffee.dds\"\n    dynamic_historical_event = {\n        tag = TUR\n        from = 1450.1.1\n        to = 1836.1.1\n        monthly_chance = 5\n    }\n    trigger = {\n        religion.group = religion_group:muslim\n        government_type = government_type:monarchy\n        num_locations >= 30\n        OR = {\n            AND = {\n                OR = {\n                    sol_obs_display_hot20_share_coffee >= 0.25\n                    var:sol_obs_outcome_coffee ?= 1\n                }\n                sol_obs_country_visible_tobacco = yes\n            }\n            AND = {\n                OR = {\n                    sol_obs_display_hot20_share_tobacco >= 0.25\n                    var:sol_obs_outcome_tobacco ?= 1\n                }\n                sol_obs_country_visible_coffee = yes\n            }\n        }\n        OR = {\n            NOT = { has_variable = sol_obs_outcome_coffee }\n            NOT = { has_variable = sol_obs_outcome_tobacco }\n        }\n    }\n    option = {\n        name = sol_obs_dhe.2.a\n        historical_option = yes\n        ai_will_select = { value = 75 }\n        sol_obs_shift_dual_stance = { value = -40 }\n        unlock_cabinet_action_effect = { type = sol_obs_nocturnal_crackdown }\n    }\n    option = {\n        name = sol_obs_dhe.2.b\n        ai_will_select = { value = 25 }\n        sol_obs_shift_dual_stance = { value = 25 }\n        unlock_estate_privilege_effect = { type = sol_obs_coffee_tobacco_tax_farm }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_dhe.2.a\n    historical_option = yes\n    ai_will_select = { value = 75 }\n    sol_obs_shift_dual_stance = { value = -40 }\n    unlock_cabinet_action_effect = { type = sol_obs_nocturnal_crackdown }\n}",
          "name": {
            "key": "sol_obs_dhe.2.a",
            "raw_zh": "关停咖啡馆，派人连夜巡查。",
            "zh": "关停咖啡馆，派人连夜巡查。",
            "raw_en": "Shut the doors and send the patrols.",
            "en": "Shut the doors and send the patrols."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 75 }",
            "base": "75",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_shift_dual_stance",
              "raw": "sol_obs_shift_dual_stance = { value = -40 }",
              "value": "-40",
              "amount": "-40",
              "target": "",
              "summary": {
                "zh": "咖啡和烟草各自在风尚尚未定型时，态度降低 40",
                "en": "Decrease coffee and tobacco stance by 40 each where the respective fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_shift_dual_stance",
                "sol_obs_change_stance_coffee",
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_shift_dual_stance_tt_neg",
                "raw_zh": "咖啡和烟草各自在风尚尚未定型时，态度降低 $VALUE|0Y$",
                "zh": "咖啡和烟草各自在风尚尚未定型时，态度降低 $VALUE|0Y$",
                "raw_en": "Decrease coffee and tobacco stance by $VALUE|0Y$ each where the respective fashion is unsettled",
                "en": "Decrease coffee and tobacco stance by $VALUE|0Y$ each where the respective fashion is unsettled"
              }
            },
            {
              "action": "unlock_cabinet_action_effect",
              "raw": "unlock_cabinet_action_effect = { type = sol_obs_nocturnal_crackdown }",
              "value": "",
              "amount": "",
              "target": "sol_obs_nocturnal_crackdown",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_cabinet_action_effect",
                  "key": "sol_obs_nocturnal_crackdown",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": true,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.2.b\n    ai_will_select = { value = 25 }\n    sol_obs_shift_dual_stance = { value = 25 }\n    unlock_estate_privilege_effect = { type = sol_obs_coffee_tobacco_tax_farm }\n}",
          "name": {
            "key": "sol_obs_dhe.2.b",
            "raw_zh": "准许营业，由他们缴税。",
            "zh": "准许营业，由他们缴税。",
            "raw_en": "Let them pay for the privilege.",
            "en": "Let them pay for the privilege."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 25 }",
            "base": "25",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_shift_dual_stance",
              "raw": "sol_obs_shift_dual_stance = { value = 25 }",
              "value": "25",
              "amount": "25",
              "target": "",
              "summary": {
                "zh": "咖啡和烟草各自在风尚尚未定型时，态度提高 25",
                "en": "Increase coffee and tobacco stance by 25 each where the respective fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_shift_dual_stance",
                "sol_obs_change_stance_coffee",
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_shift_dual_stance_tt",
                "raw_zh": "咖啡和烟草各自在风尚尚未定型时，态度提高 $VALUE|0Y$",
                "zh": "咖啡和烟草各自在风尚尚未定型时，态度提高 $VALUE|0Y$",
                "raw_en": "Increase coffee and tobacco stance by $VALUE|0Y$ each where the respective fashion is unsettled",
                "en": "Increase coffee and tobacco stance by $VALUE|0Y$ each where the respective fashion is unsettled"
              }
            },
            {
              "action": "unlock_estate_privilege_effect",
              "raw": "unlock_estate_privilege_effect = { type = sol_obs_coffee_tobacco_tax_farm }",
              "value": "",
              "amount": "",
              "target": "sol_obs_coffee_tobacco_tax_farm",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_estate_privilege_effect",
                  "key": "sol_obs_coffee_tobacco_tax_farm",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "宗教组 = 伊斯兰教",
          "en": "religion.group = religion group:muslim"
        },
        {
          "zh": "政体 = 君主制",
          "en": "government type = government type:monarchy"
        },
        {
          "zh": "地点数 >= 30",
          "en": "num locations >= 30"
        },
        {
          "zh": "(((咖啡热度 ≥20 占比 >= 25% 或 咖啡结局 ?= 痴迷) 且 烟草局势可见) 或 ((烟草热度 ≥20 占比 >= 25% 或 烟草结局 ?= 痴迷) 且 咖啡局势可见))",
          "en": "(((coffee share at heat ≥20 >= 25% or coffee outcome ?= Obsession) and tobacco situation visible) or ((tobacco share at heat ≥20 >= 25% or tobacco outcome ?= Obsession) and coffee situation visible))"
        },
        {
          "zh": "(咖啡结局尚未确定 或 烟草结局尚未确定)",
          "en": "(coffee outcome unsettled or tobacco outcome unsettled)"
        }
      ],
      "immediate_effects": [],
      "after_effects": [],
      "trigger": "trigger = {\n    religion.group = religion_group:muslim\n    government_type = government_type:monarchy\n    num_locations >= 30\n    OR = {\n        AND = {\n            OR = {\n                sol_obs_display_hot20_share_coffee >= 0.25\n                var:sol_obs_outcome_coffee ?= 1\n            }\n            sol_obs_country_visible_tobacco = yes\n        }\n        AND = {\n            OR = {\n                sol_obs_display_hot20_share_tobacco >= 0.25\n                var:sol_obs_outcome_tobacco ?= 1\n            }\n            sol_obs_country_visible_coffee = yes\n        }\n    }\n    OR = {\n        NOT = { has_variable = sol_obs_outcome_coffee }\n        NOT = { has_variable = sol_obs_outcome_tobacco }\n    }\n}",
      "immediate": "",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": true,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
      "line_number": 55
    },
    {
      "id": "sol_obs_dhe.3",
      "namespace": "sol_obs_dhe",
      "category": "historical_dhe",
      "game_category": "",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_dhe.3.title",
        "raw_zh": "偷运摩卡咖啡苗",
        "zh": "偷运摩卡咖啡苗",
        "raw_en": "Smuggling the Mocha Beans",
        "en": "Smuggling the Mocha Beans"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_dhe.3.desc",
            "raw_zh": "多年来，欧洲商人一直依靠红海沿岸的摩卡港供应咖啡。从东印度驶来的商船在这里装满咖啡豆，也门的种植者却严加看管咖啡树苗，防止有人把树苗带出产区。\\n\\n如今，同一品种的咖啡树已经在马拉巴尔海岸扎根，荷兰商船经常在这里停靠。长期依赖摩卡供货的欧洲咖啡商，第一次有了在东印度自行种植咖啡的机会。",
            "zh": "多年来，欧洲商人一直依靠红海沿岸的摩卡港供应咖啡。从东印度驶来的商船在这里装满咖啡豆，也门的种植者却严加看管咖啡树苗，防止有人把树苗带出产区。\\n\\n如今，同一品种的咖啡树已经在马拉巴尔海岸扎根，荷兰商船经常在这里停靠。长期依赖摩卡供货的欧洲咖啡商，第一次有了在东印度自行种植咖啡的机会。",
            "raw_en": "For years European merchants have depended on the port of Mocha for their supplies of coffee. Ships from the Indies take on whole cargoes of beans at this Red Sea port, but the growers of Yemen guard their stocks of living plants closely.\\n\\nCoffee trees of the same stock now flourish on the Malabar Coast, within reach of Dutch shipping. For the first time, the merchants who carry coffee to Europe have the means to raise a crop of their own in the East Indies.",
            "en": "For years European merchants have depended on the port of Mocha for their supplies of coffee. Ships from the Indies take on whole cargoes of beans at this Red Sea port, but the growers of Yemen guard their stocks of living plants closely.\\n\\nCoffee trees of the same stock now flourish on the Malabar Coast, within reach of Dutch shipping. For the first time, the merchants who carry coffee to Europe have the means to raise a crop of their own in the East Indies."
          },
          "condition": ""
        }
      ],
      "historical_info": {
        "key": "sol_obs_dhe.3.historical_info",
        "raw_zh": "17世纪末，荷兰东印度公司从马拉巴尔向爪哇引种咖啡。第一批种植未能成功，后来运抵的咖啡苗成活，爪哇逐渐成为咖啡出口地。",
        "zh": "17世纪末，荷兰东印度公司从马拉巴尔向爪哇引种咖啡。第一批种植未能成功，后来运抵的咖啡苗成活，爪哇逐渐成为咖啡出口地。",
        "raw_en": "The Dutch East India Company brought coffee plants from Malabar to Java in the late seventeenth century. After an early planting failed, a later shipment took root and Java became an exporter.",
        "en": "The Dutch East India Company brought coffee plants from Malabar to Java in the late seventeenth century. After an early planting failed, a later shipment took root and Java became an exporter."
      },
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/icons/trade_goods/illustrations/icon_goods_coffee.dds",
      "illustration": "",
      "dynamic_historical_event": {
        "tags": [
          "HOL",
          "NED"
        ],
        "from": "1500.1.1",
        "to": "1836.1.1",
        "monthly_chance": "5"
      },
      "firing_sources": [
        {
          "kind": "dhe",
          "chain": [
            "dynamic_historical_event"
          ],
          "guards": [],
          "dispatch": "dynamic_historical_event = {\n    tag = HOL\n    tag = NED\n    from = 1500.1.1\n    to = 1836.1.1\n    monthly_chance = 5\n}",
          "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
          "line_number": 117
        }
      ],
      "raw": "sol_obs_dhe.3 = {\n    type = country_event\n    title = sol_obs_dhe.3.title\n    desc = sol_obs_dhe.3.desc\n    historical_info = sol_obs_dhe.3.historical_info\n    outcome = neutral\n    fire_only_once = yes\n    image = \"gfx/interface/icons/trade_goods/illustrations/icon_goods_coffee.dds\"\n    dynamic_historical_event = {\n        tag = HOL\n        tag = NED\n        from = 1500.1.1\n        to = 1836.1.1\n        monthly_chance = 5\n    }\n    trigger = {\n        capital ?= { continent = continent:europe }\n        OR = {\n            has_global_variable = sol_obs_sit_age_coffee\n            sol_obs_country_visible_coffee = yes\n        }\n        region:indonesia_region = {\n            any_location_in_region = {\n                count >= 2\n                is_land = yes\n                region = region:indonesia_region\n                owner ?= {\n                    OR = {\n                        this = root\n                        AND = {\n                            is_colonial_subject = yes\n                            overlord ?= root\n                        }\n                    }\n                }\n                NOR = {\n                    raw_material ?= goods:coffee\n                }\n            }\n        }\n    }\n    option = {\n        name = sol_obs_dhe.3.a\n        historical_option = yes\n        ai_will_select = { value = 75 }\n        sol_obs_plant_java_coffee = yes\n        unlock_building_effect = { type = sol_obs_java_coffee_estate }\n    }\n    option = {\n        name = sol_obs_dhe.3.b\n        ai_will_select = { value = 25 }\n        sol_obs_discover_mocha_route = yes\n        change_gold_effect = { scale = 6 }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_dhe.3.a\n    historical_option = yes\n    ai_will_select = { value = 75 }\n    sol_obs_plant_java_coffee = yes\n    unlock_building_effect = { type = sol_obs_java_coffee_estate }\n}",
          "name": {
            "key": "sol_obs_dhe.3.a",
            "raw_zh": "把咖啡苗运上船。",
            "zh": "把咖啡苗运上船。",
            "raw_en": "Get the seedlings aboard.",
            "en": "Get the seedlings aboard."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 75 }",
            "base": "75",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_plant_java_coffee",
              "raw": "sol_obs_plant_java_coffee = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "在印度尼西亚最多选三处合适的地点改种咖啡",
                "en": "Convert up to 3 eligible locations in Indonesia to coffee production"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_plant_java_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_plant_java_coffee_tt",
                "raw_zh": "在印度尼西亚最多选三处合适的地点改种咖啡",
                "zh": "在印度尼西亚最多选三处合适的地点改种咖啡",
                "raw_en": "Convert up to 3 eligible locations in Indonesia to coffee production",
                "en": "Convert up to 3 eligible locations in Indonesia to coffee production"
              }
            },
            {
              "action": "unlock_building_effect",
              "raw": "unlock_building_effect = { type = sol_obs_java_coffee_estate }",
              "value": "",
              "amount": "",
              "target": "sol_obs_java_coffee_estate",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_building_effect",
                  "key": "sol_obs_java_coffee_estate",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": true,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.3.b\n    ai_will_select = { value = 25 }\n    sol_obs_discover_mocha_route = yes\n    change_gold_effect = { scale = 6 }\n}",
          "name": {
            "key": "sol_obs_dhe.3.b",
            "raw_zh": "绘制航线，继续从摩卡采购。",
            "zh": "绘制航线，继续从摩卡采购。",
            "raw_en": "Chart the route and keep buying from Mocha.",
            "en": "Chart the route and keep buying from Mocha."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 25 }",
            "base": "25",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_discover_mocha_route",
              "raw": "sol_obs_discover_mocha_route = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "探索也门、红海和阿拉伯海沿线地区",
                "en": "Discover areas along the Yemen, Red Sea and Arabian Sea route"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_discover_mocha_route"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_discover_mocha_route_tt",
                "raw_zh": "探索也门、红海和阿拉伯海沿线地区",
                "zh": "探索也门、红海和阿拉伯海沿线地区",
                "raw_en": "Discover areas along the Yemen, Red Sea and Arabian Sea route",
                "en": "Discover areas along the Yemen, Red Sea and Arabian Sea route"
              }
            },
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 6 }",
              "value": "6",
              "amount": "6",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +6",
                "en": "Gold scale +6"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "首都 (大洲 = 欧洲)",
          "en": "capital (continent = continent:europe)"
        },
        {
          "zh": "(存在 咖啡局势月龄 或 咖啡局势可见)",
          "en": "(Present · coffee situation age or coffee situation visible)"
        },
        {
          "zh": "region:indonesia_region (区域内地点 (数量 >= 2 · 陆地 · 地区 = region:indonesia_region · 所有者 ((当前对象 = 本国 或 (殖民附属国 且 宗主国 ?= 本国))) · 均不满足(原料 ?= 咖啡)))",
          "en": "region:indonesia region (any location in region (count >= 2 · is land · region = region:indonesia region · owner ((this = root or (is colonial subject and overlord ?= root))) · not (raw material ?= goods:coffee)))"
        }
      ],
      "immediate_effects": [],
      "after_effects": [],
      "trigger": "trigger = {\n    capital ?= { continent = continent:europe }\n    OR = {\n        has_global_variable = sol_obs_sit_age_coffee\n        sol_obs_country_visible_coffee = yes\n    }\n    region:indonesia_region = {\n        any_location_in_region = {\n            count >= 2\n            is_land = yes\n            region = region:indonesia_region\n            owner ?= {\n                OR = {\n                    this = root\n                    AND = {\n                        is_colonial_subject = yes\n                        overlord ?= root\n                    }\n                }\n            }\n            NOR = {\n                raw_material ?= goods:coffee\n            }\n        }\n    }\n}",
      "immediate": "",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": true,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
      "line_number": 109
    },
    {
      "id": "sol_obs_dhe.4",
      "namespace": "sol_obs_dhe",
      "category": "historical_dhe",
      "game_category": "",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_dhe.4.title",
        "raw_zh": "普罗科普启蒙沙龙",
        "zh": "普罗科普启蒙沙龙",
        "raw_en": "The Enlightenment Coffeehouses",
        "en": "The Enlightenment Coffeehouses"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_dhe.4.desc",
            "raw_zh": "巴黎的作家和演员常在普罗科普咖啡馆聚会。过去，文学和哲学上的争论大多局限在贵族沙龙和学术团体之内。如今，巴黎各家咖啡馆的常客也纷纷加入了辩论。\\n\\n印刷商把争论传到外省，当地读者关注大臣的进退，就像关注新剧上演后的反响一样。公众对王室政策的评论也随印刷品传遍各地，远远超出了巴黎警方的管辖范围。",
            "zh": "巴黎的作家和演员常在普罗科普咖啡馆聚会。过去，文学和哲学上的争论大多局限在贵族沙龙和学术团体之内。如今，巴黎各家咖啡馆的常客也纷纷加入了辩论。\\n\\n印刷商把争论传到外省，当地读者关注大臣的进退，就像关注新剧上演后的反响一样。公众对王室政策的评论也随印刷品传遍各地，远远超出了巴黎警方的管辖范围。",
            "raw_en": "The Café Procope has become a favourite haunt of writers and actors in Paris. Throughout the city, coffeehouses now draw a wider public into literary and philosophical debates once largely confined to the salons of the nobility and the learned societies.\\n\\nPrinters carry these disputes into the provinces, where readers follow the fortunes of a minister as closely as the reception of a new play. The policies of the Crown now come before a public whose judgements circulate well beyond the reach of the Paris police.",
            "en": "The Café Procope has become a favourite haunt of writers and actors in Paris. Throughout the city, coffeehouses now draw a wider public into literary and philosophical debates once largely confined to the salons of the nobility and the learned societies.\\n\\nPrinters carry these disputes into the provinces, where readers follow the fortunes of a minister as closely as the reception of a new play. The policies of the Crown now come before a public whose judgements circulate well beyond the reach of the Paris police."
          },
          "condition": ""
        }
      ],
      "historical_info": {
        "key": "sol_obs_dhe.4.historical_info",
        "raw_zh": "普罗科普咖啡馆于1686年在巴黎开业。到了18世纪，作家和学者常在那里聚会。这样的讨论也出现在巴黎许多其他咖啡馆里。",
        "zh": "普罗科普咖啡馆于1686年在巴黎开业。到了18世纪，作家和学者常在那里聚会。这样的讨论也出现在巴黎许多其他咖啡馆里。",
        "raw_en": "The Café Procope opened in Paris in 1686. In the following century it became a meeting place for writers and intellectuals, part of a wider culture of discussion in Parisian cafés.",
        "en": "The Café Procope opened in Paris in 1686. In the following century it became a meeting place for writers and intellectuals, part of a wider culture of discussion in Parisian cafés."
      },
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/icons/trade_goods/illustrations/icon_goods_coffee.dds",
      "illustration": "",
      "dynamic_historical_event": {
        "tags": [
          "FRA"
        ],
        "from": "1550.1.1",
        "to": "1836.1.1",
        "monthly_chance": "5"
      },
      "firing_sources": [
        {
          "kind": "dhe",
          "chain": [
            "dynamic_historical_event"
          ],
          "guards": [],
          "dispatch": "dynamic_historical_event = {\n    tag = FRA\n    from = 1550.1.1\n    to = 1836.1.1\n    monthly_chance = 5\n}",
          "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
          "line_number": 173
        }
      ],
      "raw": "sol_obs_dhe.4 = {\n    type = country_event\n    title = sol_obs_dhe.4.title\n    desc = sol_obs_dhe.4.desc\n    historical_info = sol_obs_dhe.4.historical_info\n    outcome = neutral\n    fire_only_once = yes\n    image = \"gfx/interface/icons/trade_goods/illustrations/icon_goods_coffee.dds\"\n    dynamic_historical_event = {\n        tag = FRA\n        from = 1550.1.1\n        to = 1836.1.1\n        monthly_chance = 5\n    }\n    trigger = {\n        current_age_or_later = { age = age_4_reformation }\n        OR = {\n            capital ?= { sol_obs_x_coffee >= 45 }\n            var:sol_obs_outcome_coffee ?= 1\n        }\n        any_owned_location = {\n            count >= 3\n            OR = {\n                location_rank = location_rank:town\n                location_rank = location_rank:city\n                location_rank = location_rank:megalopolis\n            }\n        }\n    }\n    option = {\n        name = sol_obs_dhe.4.a\n        historical_option = yes\n        ai_will_select = { value = 75 }\n        unlock_building_effect = { type = sol_obs_enlightenment_coffeehouse }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_right }\n    }\n    option = {\n        name = sol_obs_dhe.4.b\n        ai_will_select = { value = 25 }\n        unlock_cabinet_action_effect = { type = sol_obs_salon_surveillance }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_left }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_dhe.4.a\n    historical_option = yes\n    ai_will_select = { value = 75 }\n    unlock_building_effect = { type = sol_obs_enlightenment_coffeehouse }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_right }\n}",
          "name": {
            "key": "sol_obs_dhe.4.a",
            "raw_zh": "就让他们继续讨论吧。",
            "zh": "就让他们继续讨论吧。",
            "raw_en": "Let the conversation continue.",
            "en": "Let the conversation continue."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 75 }",
            "base": "75",
            "factors": []
          },
          "effects": [
            {
              "action": "unlock_building_effect",
              "raw": "unlock_building_effect = { type = sol_obs_enlightenment_coffeehouse }",
              "value": "",
              "amount": "",
              "target": "sol_obs_enlightenment_coffeehouse",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_building_effect",
                  "key": "sol_obs_enlightenment_coffeehouse",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_right }",
              "value": "societal_value_move_to_right",
              "amount": "10",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 +10",
                "en": "change societal value · traditionalist vs innovative +10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": true,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.4.b\n    ai_will_select = { value = 25 }\n    unlock_cabinet_action_effect = { type = sol_obs_salon_surveillance }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_left }\n}",
          "name": {
            "key": "sol_obs_dhe.4.b",
            "raw_zh": "给我们的密探留张桌子。",
            "zh": "给我们的密探留张桌子。",
            "raw_en": "Reserve a table for our informants.",
            "en": "Reserve a table for our informants."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 25 }",
            "base": "25",
            "factors": []
          },
          "effects": [
            {
              "action": "unlock_cabinet_action_effect",
              "raw": "unlock_cabinet_action_effect = { type = sol_obs_salon_surveillance }",
              "value": "",
              "amount": "",
              "target": "sol_obs_salon_surveillance",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_cabinet_action_effect",
                  "key": "sol_obs_salon_surveillance",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_left }",
              "value": "societal_value_move_to_left",
              "amount": "-10",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 -10",
                "en": "change societal value · traditionalist vs innovative -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "所处时代不早于 宗教改革时代",
          "en": "current age or later age 4 reformation"
        },
        {
          "zh": "(首都 (咖啡热度 >= 45) 或 咖啡结局 ?= 痴迷)",
          "en": "(capital (coffee heat >= 45) or coffee outcome ?= Obsession)"
        },
        {
          "zh": "存在自有地点 (数量 >= 3 · (地点等级 = 城镇 或 地点等级 = 城市 或 地点等级 = 大都市))",
          "en": "any owned location (count >= 3 · (location rank = location rank:town or location rank = location rank:city or location rank = location rank:megalopolis))"
        }
      ],
      "immediate_effects": [],
      "after_effects": [],
      "trigger": "trigger = {\n    current_age_or_later = { age = age_4_reformation }\n    OR = {\n        capital ?= { sol_obs_x_coffee >= 45 }\n        var:sol_obs_outcome_coffee ?= 1\n    }\n    any_owned_location = {\n        count >= 3\n        OR = {\n            location_rank = location_rank:town\n            location_rank = location_rank:city\n            location_rank = location_rank:megalopolis\n        }\n    }\n}",
      "immediate": "",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": true,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
      "line_number": 165
    },
    {
      "id": "sol_obs_dhe.5",
      "namespace": "sol_obs_dhe",
      "category": "historical_dhe",
      "game_category": "",
      "commodity": "shared",
      "goods": [
        "coffee",
        "tea"
      ],
      "title": {
        "key": "sol_obs_dhe.5.title",
        "raw_zh": "凯瑟琳公主的嫁妆",
        "zh": "凯瑟琳公主的嫁妆",
        "raw_en": "The Princess's Dowry of Tea",
        "en": "The Princess's Dowry of Tea"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_dhe.5.desc",
            "raw_zh": "英格兰的药店很早就开始少量出售亚洲茶叶。最近，王室正与一个在东方贸易中占有重要地位的国家商谈联姻。随着婚事的消息传回国内，公主家中每天以茶待客的习惯也引起了宫廷的关注。\\n\\n公主爱喝茶的消息很快就在贵族之间传开了。婚约的条款还没有谈妥，经营东方贸易的商人就已经陆续收到了来自王国各地贵族家庭的茶叶订单。",
            "zh": "英格兰的药店很早就开始少量出售亚洲茶叶。最近，王室正与一个在东方贸易中占有重要地位的国家商谈联姻。随着婚事的消息传回国内，公主家中每天以茶待客的习惯也引起了宫廷的关注。\\n\\n公主爱喝茶的消息很快就在贵族之间传开了。婚约的条款还没有谈妥，经营东方贸易的商人就已经陆续收到了来自王国各地贵族家庭的茶叶订单。",
            "raw_en": "English apothecaries have long sold small quantities of tea from Asia. Now the Crown is negotiating a marriage with a princess from a nation prominent in the eastern trade. Reports that tea is served daily to guests in her household have aroused considerable interest at court.\\n\\nNews of the princess's taste has spread among the nobility. Merchants engaged in the eastern trade are already receiving orders for tea from great households across the kingdom, well before the terms of the marriage have been settled.",
            "en": "English apothecaries have long sold small quantities of tea from Asia. Now the Crown is negotiating a marriage with a princess from a nation prominent in the eastern trade. Reports that tea is served daily to guests in her household have aroused considerable interest at court.\\n\\nNews of the princess's taste has spread among the nobility. Merchants engaged in the eastern trade are already receiving orders for tea from great households across the kingdom, well before the terms of the marriage have been settled."
          },
          "condition": ""
        }
      ],
      "historical_info": {
        "key": "sol_obs_dhe.5.historical_info",
        "raw_zh": "布拉干萨的凯瑟琳于1662年嫁给查理二世。当时英格兰已经有人喝茶，而凯瑟琳及其家人的饮茶习惯使茶在宫廷里更受欢迎。",
        "zh": "布拉干萨的凯瑟琳于1662年嫁给查理二世。当时英格兰已经有人喝茶，而凯瑟琳及其家人的饮茶习惯使茶在宫廷里更受欢迎。",
        "raw_en": "Catherine of Braganza married Charles II in 1662. Tea was already known in England, and its association with Catherine's household helped make it fashionable at court.",
        "en": "Catherine of Braganza married Charles II in 1662. Tea was already known in England, and its association with Catherine's household helped make it fashionable at court."
      },
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/icons/trade_goods/illustrations/icon_goods_tea.dds",
      "illustration": "",
      "dynamic_historical_event": {
        "tags": [
          "ENG",
          "GBR"
        ],
        "from": "1480.1.1",
        "to": "1836.1.1",
        "monthly_chance": "5"
      },
      "firing_sources": [
        {
          "kind": "dhe",
          "chain": [
            "dynamic_historical_event"
          ],
          "guards": [],
          "dispatch": "dynamic_historical_event = {\n    tag = ENG\n    tag = GBR\n    from = 1480.1.1\n    to = 1836.1.1\n    monthly_chance = 5\n}",
          "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
          "line_number": 217
        }
      ],
      "raw": "sol_obs_dhe.5 = {\n    type = country_event\n    title = sol_obs_dhe.5.title\n    desc = sol_obs_dhe.5.desc\n    historical_info = sol_obs_dhe.5.historical_info\n    outcome = neutral\n    fire_only_once = yes\n    image = \"gfx/interface/icons/trade_goods/illustrations/icon_goods_tea.dds\"\n    dynamic_historical_event = {\n        tag = ENG\n        tag = GBR\n        from = 1480.1.1\n        to = 1836.1.1\n        monthly_chance = 5\n    }\n    trigger = {\n        current_age_or_later = { age = age_3_discovery }\n        religion.group = religion_group:christian\n        government_type = government_type:monarchy\n        NOT = { var:sol_obs_outcome_tea ?= -1 }\n        any_country = {\n            AND = {\n                this != root\n                is_subject = no\n                at_war = no\n                religion.group = religion_group:christian\n                capital ?= { continent = continent:europe }\n                has_ports = yes\n                NOR = { is_rival_of = root root = { is_rival_of = prev } }\n                OR = {\n                    any_market_with_merchants = {\n                        location ?= {\n                            continent = continent:asia\n                        }\n                    }\n                    any_owned_location = {\n                        continent = continent:asia\n                    }\n                }\n            }\n        }\n    }\n    immediate = {\n        if = {\n            limit = {\n                c:POR ?= {\n                    AND = {\n                        this != root\n                        is_subject = no\n                        at_war = no\n                        religion.group = religion_group:christian\n                        capital ?= { continent = continent:europe }\n                        has_ports = yes\n                        NOR = { is_rival_of = root root = { is_rival_of = prev } }\n                        OR = {\n                            any_market_with_merchants = {\n                                location ?= {\n                                    continent = continent:asia\n                                }\n                            }\n                            any_owned_location = {\n                                continent = continent:asia\n                            }\n                        }\n                    }\n                }\n            }\n            c:POR ?= {\n                save_scope_as = dowry_partner\n            }\n        }\n        else = {\n            random_country = {\n                limit = {\n                    AND = {\n                        this != root\n                        is_subject = no\n                        at_war = no\n                        religion.group = religion_group:christian\n                        capital ?= { continent = continent:europe }\n                        has_ports = yes\n                        NOR = { is_rival_of = root root = { is_rival_of = prev } }\n                        OR = {\n                            any_market_with_merchants = {\n                                location ?= {\n                                    continent = continent:asia\n                                }\n                            }\n                            any_owned_location = {\n                                continent = continent:asia\n                            }\n                        }\n                    }\n                }\n                save_scope_as = dowry_partner\n            }\n        }\n    }\n    option = {\n        name = sol_obs_dhe.5.a\n        historical_option = yes\n        ai_will_select = { value = 75 }\n        sol_obs_arrange_royal_tea_marriage = yes\n        unlock_estate_privilege_effect = { type = sol_obs_royal_tea_charter }\n    }\n    option = {\n        name = sol_obs_dhe.5.b\n        ai_will_select = { value = 25 }\n        sol_obs_change_stance_coffee = { value = 25 }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_left }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_dhe.5.a\n    historical_option = yes\n    ai_will_select = { value = 75 }\n    sol_obs_arrange_royal_tea_marriage = yes\n    unlock_estate_privilege_effect = { type = sol_obs_royal_tea_charter }\n}",
          "name": {
            "key": "sol_obs_dhe.5.a",
            "raw_zh": "筹备婚礼吧。",
            "zh": "筹备婚礼吧。",
            "raw_en": "Arrange the wedding.",
            "en": "Arrange the wedding."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 75 }",
            "base": "75",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_arrange_royal_tea_marriage",
              "raw": "sol_obs_arrange_royal_tea_marriage = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "与选定的贸易伙伴国联姻",
                "en": "Arrange a royal marriage with the selected trading partner"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_arrange_royal_tea_marriage"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_arrange_royal_tea_marriage_tt",
                "raw_zh": "与选定的贸易伙伴国联姻",
                "zh": "与选定的贸易伙伴国联姻",
                "raw_en": "Arrange a royal marriage with the selected trading partner",
                "en": "Arrange a royal marriage with the selected trading partner"
              }
            },
            {
              "action": "unlock_estate_privilege_effect",
              "raw": "unlock_estate_privilege_effect = { type = sol_obs_royal_tea_charter }",
              "value": "",
              "amount": "",
              "target": "sol_obs_royal_tea_charter",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_estate_privilege_effect",
                  "key": "sol_obs_royal_tea_charter",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": true,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.5.b\n    ai_will_select = { value = 25 }\n    sol_obs_change_stance_coffee = { value = 25 }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_left }\n}",
          "name": {
            "key": "sol_obs_dhe.5.b",
            "raw_zh": "回绝婚事吧。我们有咖啡。",
            "zh": "回绝婚事吧。我们有咖啡。",
            "raw_en": "Decline the match. We have coffee.",
            "en": "Decline the match. We have coffee."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 25 }",
            "base": "25",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = 25 }",
              "value": "25",
              "amount": "25",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 25",
                "en": "Increase coffee [sol_obs_stance|e] by 25 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_left }",
              "value": "societal_value_move_to_left",
              "amount": "-10",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 -10",
                "en": "change societal value · traditionalist vs innovative -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "所处时代不早于 地理大发现时代",
          "en": "current age or later age 3 discovery"
        },
        {
          "zh": "宗教组 = 基督教",
          "en": "religion.group = religion group:christian"
        },
        {
          "zh": "政体 = 君主制",
          "en": "government type = government type:monarchy"
        },
        {
          "zh": "非(茶结局 ?= 排斥)",
          "en": "not (tea outcome ?= Rejection)"
        },
        {
          "zh": "存在国家 ((当前对象 != 本国 且 附属国 = 否 且 处于战争 = 否 且 宗教组 = 基督教 且 首都 (大洲 = 欧洲) 且 拥有港口 且 均不满足(宿敌 = 本国 或 本国 (宿敌 = prev)) 且 (有商人的市场 (地点 (大洲 = 亚洲)) 或 存在自有地点 (大洲 = 亚洲))))",
          "en": "any country ((this != root and is subject = no and at war = no and religion.group = religion group:christian and capital (continent = continent:europe) and has ports and not (is rival of = root or root (is rival of = prev)) and (any market with merchants (location (continent = continent:asia)) or any owned location (continent = continent:asia))))"
        }
      ],
      "immediate_effects": [
        {
          "action": "save_scope_as",
          "raw": "save_scope_as = dowry_partner",
          "value": "dowry_partner",
          "amount": "dowry_partner",
          "target": "",
          "summary": {
            "zh": "保存目标 dowry_partner",
            "en": "save scope as dowry_partner"
          },
          "context": [
            {
              "zh": "若 (c:POR ((当前对象 != 本国 且 附属国 = 否 且 处于战争 = 否 且 宗教组 = 基督教 且 首都 (大洲 = 欧洲) 且 拥有港口 且 均不满足(宿敌 = 本国 或 本国 (宿敌 = prev)) 且 (有商人的市场 (地点 (大洲 = 亚洲)) 或 存在自有地点 (大洲 = 亚洲)))))",
              "en": "if (c:POR ((this != root and is subject = no and at war = no and religion.group = religion group:christian and capital (continent = continent:europe) and has ports and not (is rival of = root or root (is rival of = prev)) and (any market with merchants (location (continent = continent:asia)) or any owned location (continent = continent:asia)))))"
            },
            {
              "zh": "c:POR",
              "en": "c:POR"
            }
          ],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "save_scope_as",
          "raw": "save_scope_as = dowry_partner",
          "value": "dowry_partner",
          "amount": "dowry_partner",
          "target": "",
          "summary": {
            "zh": "保存目标 dowry_partner",
            "en": "save scope as dowry_partner"
          },
          "context": [
            {
              "zh": "否则",
              "en": "else"
            },
            {
              "zh": "随机国家 ((当前对象 != 本国 且 附属国 = 否 且 处于战争 = 否 且 宗教组 = 基督教 且 首都 (大洲 = 欧洲) 且 拥有港口 且 均不满足(宿敌 = 本国 或 本国 (宿敌 = prev)) 且 (有商人的市场 (地点 (大洲 = 亚洲)) 或 存在自有地点 (大洲 = 亚洲))))",
              "en": "random country ((this != root and is subject = no and at war = no and religion.group = religion group:christian and capital (continent = continent:europe) and has ports and not (is rival of = root or root (is rival of = prev)) and (any market with merchants (location (continent = continent:asia)) or any owned location (continent = continent:asia))))"
            }
          ],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    current_age_or_later = { age = age_3_discovery }\n    religion.group = religion_group:christian\n    government_type = government_type:monarchy\n    NOT = { var:sol_obs_outcome_tea ?= -1 }\n    any_country = {\n        AND = {\n            this != root\n            is_subject = no\n            at_war = no\n            religion.group = religion_group:christian\n            capital ?= { continent = continent:europe }\n            has_ports = yes\n            NOR = { is_rival_of = root root = { is_rival_of = prev } }\n            OR = {\n                any_market_with_merchants = {\n                    location ?= {\n                        continent = continent:asia\n                    }\n                }\n                any_owned_location = {\n                    continent = continent:asia\n                }\n            }\n        }\n    }\n}",
      "immediate": "immediate = {\n    if = {\n        limit = {\n            c:POR ?= {\n                AND = {\n                    this != root\n                    is_subject = no\n                    at_war = no\n                    religion.group = religion_group:christian\n                    capital ?= { continent = continent:europe }\n                    has_ports = yes\n                    NOR = { is_rival_of = root root = { is_rival_of = prev } }\n                    OR = {\n                        any_market_with_merchants = {\n                            location ?= {\n                                continent = continent:asia\n                            }\n                        }\n                        any_owned_location = {\n                            continent = continent:asia\n                        }\n                    }\n                }\n            }\n        }\n        c:POR ?= {\n            save_scope_as = dowry_partner\n        }\n    }\n    else = {\n        random_country = {\n            limit = {\n                AND = {\n                    this != root\n                    is_subject = no\n                    at_war = no\n                    religion.group = religion_group:christian\n                    capital ?= { continent = continent:europe }\n                    has_ports = yes\n                    NOR = { is_rival_of = root root = { is_rival_of = prev } }\n                    OR = {\n                        any_market_with_merchants = {\n                            location ?= {\n                                continent = continent:asia\n                            }\n                        }\n                        any_owned_location = {\n                            continent = continent:asia\n                        }\n                    }\n                }\n            }\n            save_scope_as = dowry_partner\n        }\n    }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": true,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
      "line_number": 209
    },
    {
      "id": "sol_obs_dhe.6",
      "namespace": "sol_obs_dhe",
      "category": "historical_dhe",
      "game_category": "",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_dhe.6.title",
        "raw_zh": "万里茶道与恰克图茶市",
        "zh": "万里茶道与恰克图茶市",
        "raw_en": "The Great Tea Road",
        "en": "The Great Tea Road"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_dhe.6.desc",
            "raw_zh": "随着俄国各地对茶叶的需求不断增长，边境集市恰克图逐渐成了东西贸易的重镇。商队带着茶叶向北穿过蒙古草原。过去主要经营西伯利亚毛皮的商人在这里接货，再把茶叶向西运往俄国欧洲部分的城镇。\\n\\n这条商路的许多路段只有在冬季封冻后才能通行。河流如果迟迟不结冰，整季的茶叶就可能积压在边境，乌拉尔山以西的茶价也随之上涨。",
            "zh": "随着俄国各地对茶叶的需求不断增长，边境集市恰克图逐渐成了东西贸易的重镇。商队带着茶叶向北穿过蒙古草原。过去主要经营西伯利亚毛皮的商人在这里接货，再把茶叶向西运往俄国欧洲部分的城镇。\\n\\n这条商路的许多路段只有在冬季封冻后才能通行。河流如果迟迟不结冰，整季的茶叶就可能积压在边境，乌拉尔山以西的茶价也随之上涨。",
            "raw_en": "The growing demand for tea in the Russian lands has given new importance to the frontier market at Kyakhta. Caravans bring tea north across the Mongolian steppe, and merchants who once dealt chiefly in Siberian furs now carry it west to the towns of European Russia.\\n\\nMuch of this commerce depends on the winter roads. When the rivers are slow to freeze, a whole season's consignments can accumulate at the frontier while tea prices rise in markets west of the Urals.",
            "en": "The growing demand for tea in the Russian lands has given new importance to the frontier market at Kyakhta. Caravans bring tea north across the Mongolian steppe, and merchants who once dealt chiefly in Siberian furs now carry it west to the towns of European Russia.\\n\\nMuch of this commerce depends on the winter roads. When the rivers are slow to freeze, a whole season's consignments can accumulate at the frontier while tea prices rise in markets west of the Urals."
          },
          "condition": ""
        }
      ],
      "historical_info": {
        "key": "sol_obs_dhe.6.historical_info",
        "raw_zh": "俄国与清朝在1727年签订《恰克图条约》，约定边境贸易规则。此后，大批茶叶从恰克图进入俄国，经西伯利亚运往各地市场。",
        "zh": "俄国与清朝在1727年签订《恰克图条约》，约定边境贸易规则。此后，大批茶叶从恰克图进入俄国，经西伯利亚运往各地市场。",
        "raw_en": "The Treaty of Kyakhta in 1727 regulated trade on the Russian and Qing frontier. Kyakhta became a major entry point for tea carried across Siberia to Russian markets.",
        "en": "The Treaty of Kyakhta in 1727 regulated trade on the Russian and Qing frontier. Kyakhta became a major entry point for tea carried across Siberia to Russian markets."
      },
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/icons/trade_goods/illustrations/icon_goods_tea.dds",
      "illustration": "",
      "dynamic_historical_event": {
        "tags": [
          "MOS",
          "RUS",
          "NOV"
        ],
        "from": "1500.1.1",
        "to": "1836.1.1",
        "monthly_chance": "5"
      },
      "firing_sources": [
        {
          "kind": "dhe",
          "chain": [
            "dynamic_historical_event"
          ],
          "guards": [],
          "dispatch": "dynamic_historical_event = {\n    tag = MOS\n    tag = RUS\n    tag = NOV\n    from = 1500.1.1\n    to = 1836.1.1\n    monthly_chance = 5\n}",
          "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
          "line_number": 330
        }
      ],
      "raw": "sol_obs_dhe.6 = {\n    type = country_event\n    title = sol_obs_dhe.6.title\n    desc = sol_obs_dhe.6.desc\n    historical_info = sol_obs_dhe.6.historical_info\n    outcome = neutral\n    fire_only_once = yes\n    image = \"gfx/interface/icons/trade_goods/illustrations/icon_goods_tea.dds\"\n    dynamic_historical_event = {\n        tag = MOS\n        tag = RUS\n        tag = NOV\n        from = 1500.1.1\n        to = 1836.1.1\n        monthly_chance = 5\n    }\n    trigger = {\n        capital ?= { region = region:russian_region }\n        any_owned_location = {\n            OR = {\n                region = region:west_siberia_region\n                region = region:east_siberia_region\n                region = region:steppes_region\n                region = region:mongolia_region\n            }\n        }\n        any_country = {\n            is_subject = no\n            any_owned_location = {\n                raw_material ?= goods:tea\n                OR = {\n                    region = region:north_china_region\n                    region = region:east_china_region\n                    region = region:south_china_region\n                    region = region:west_china_region\n                }\n            }\n        }\n        NOT = { var:sol_obs_outcome_tea ?= -1 }\n    }\n    option = {\n        name = sol_obs_dhe.6.a\n        historical_option = yes\n        ai_will_select = { value = 75 }\n        sol_obs_discover_tea_road = yes\n        unlock_building_effect = { type = sol_obs_tea_road_caravanserai }\n    }\n    option = {\n        name = sol_obs_dhe.6.b\n        ai_will_select = { value = 25 }\n        sol_obs_change_stance_tea = { value = -25 }\n        sol_obs_dhe_move_mercantilist = yes\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_dhe.6.a\n    historical_option = yes\n    ai_will_select = { value = 75 }\n    sol_obs_discover_tea_road = yes\n    unlock_building_effect = { type = sol_obs_tea_road_caravanserai }\n}",
          "name": {
            "key": "sol_obs_dhe.6.a",
            "raw_zh": "勘查商路，沿途修建商队驿站。",
            "zh": "勘查商路，沿途修建商队驿站。",
            "raw_en": "Survey the road and provide caravan stops.",
            "en": "Survey the road and provide caravan stops."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 75 }",
            "base": "75",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_discover_tea_road",
              "raw": "sol_obs_discover_tea_road = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "探索穿过西伯利亚和蒙古边境的茶道",
                "en": "Discover the tea route through the Siberian and Mongolian frontier"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_discover_tea_road"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_discover_tea_road_tt",
                "raw_zh": "探索穿过西伯利亚和蒙古边境的茶道",
                "zh": "探索穿过西伯利亚和蒙古边境的茶道",
                "raw_en": "Discover the tea route through the Siberian and Mongolian frontier",
                "en": "Discover the tea route through the Siberian and Mongolian frontier"
              }
            },
            {
              "action": "unlock_building_effect",
              "raw": "unlock_building_effect = { type = sol_obs_tea_road_caravanserai }",
              "value": "",
              "amount": "",
              "target": "sol_obs_tea_road_caravanserai",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_building_effect",
                  "key": "sol_obs_tea_road_caravanserai",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": true,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.6.b\n    ai_will_select = { value = 25 }\n    sol_obs_change_stance_tea = { value = -25 }\n    sol_obs_dhe_move_mercantilist = yes\n}",
          "name": {
            "key": "sol_obs_dhe.6.b",
            "raw_zh": "加强对边境贸易的管制。",
            "zh": "加强对边境贸易的管制。",
            "raw_en": "Keep the border trade under tighter control.",
            "en": "Keep the border trade under tighter control."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 25 }",
            "base": "25",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = -25 }",
              "value": "-25",
              "amount": "-25",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 25",
                "en": "Decrease tea [sol_obs_stance|e] by 25 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "sol_obs_dhe_move_mercantilist",
              "raw": "sol_obs_dhe_move_mercantilist = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "向重商主义移动10点。宗教改革时代以前，改为向传统经济移动10点。",
                "en": "Move 10 points toward Mercantilism, or toward Traditional Economy before the Age of Reformation"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_dhe_move_mercantilist"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_dhe_move_mercantilist_tt",
                "raw_zh": "向重商主义移动10点。宗教改革时代以前，改为向传统经济移动10点。",
                "zh": "向重商主义移动10点。宗教改革时代以前，改为向传统经济移动10点。",
                "raw_en": "Move 10 points toward Mercantilism, or toward Traditional Economy before the Age of Reformation",
                "en": "Move 10 points toward Mercantilism, or toward Traditional Economy before the Age of Reformation"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "首都 (地区 = region:russian_region)",
          "en": "capital (region = region:russian region)"
        },
        {
          "zh": "存在自有地点 ((地区 = region:west_siberia_region 或 地区 = region:east_siberia_region 或 地区 = region:steppes_region 或 地区 = region:mongolia_region))",
          "en": "any owned location ((region = region:west siberia region or region = region:east siberia region or region = region:steppes region or region = region:mongolia region))"
        },
        {
          "zh": "存在国家 (附属国 = 否 · 存在自有地点 (原料 ?= 茶 · (地区 = region:north_china_region 或 地区 = region:east_china_region 或 地区 = region:south_china_region 或 地区 = region:west_china_region)))",
          "en": "any country (is subject = no · any owned location (raw material ?= goods:tea · (region = region:north china region or region = region:east china region or region = region:south china region or region = region:west china region)))"
        },
        {
          "zh": "非(茶结局 ?= 排斥)",
          "en": "not (tea outcome ?= Rejection)"
        }
      ],
      "immediate_effects": [],
      "after_effects": [],
      "trigger": "trigger = {\n    capital ?= { region = region:russian_region }\n    any_owned_location = {\n        OR = {\n            region = region:west_siberia_region\n            region = region:east_siberia_region\n            region = region:steppes_region\n            region = region:mongolia_region\n        }\n    }\n    any_country = {\n        is_subject = no\n        any_owned_location = {\n            raw_material ?= goods:tea\n            OR = {\n                region = region:north_china_region\n                region = region:east_china_region\n                region = region:south_china_region\n                region = region:west_china_region\n            }\n        }\n    }\n    NOT = { var:sol_obs_outcome_tea ?= -1 }\n}",
      "immediate": "",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": true,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
      "line_number": 322
    },
    {
      "id": "sol_obs_dhe.7",
      "namespace": "sol_obs_dhe",
      "category": "historical_dhe",
      "game_category": "",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_dhe.7.title",
        "raw_zh": "茶马司与以茶治边",
        "zh": "茶马司与以茶治边",
        "raw_en": "The Tea-Horse Bureau",
        "en": "The Tea-Horse Bureau"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_dhe.7.desc",
            "raw_zh": "驻守边境的骑兵常年需要从邻近的草原补充战马。当地牧民对内地出产的茶叶需求很大。长期以来，各地驻军都在指定的边市用茶叶向牧民换取马匹。\\n\\n如今，民间茶商深入草原，在马群抵达边市之前就买走了最好的马匹。随着愿意按官定比价交易的牧民逐渐减少，茶叶开始在边境仓库里积压，驻军的战马却日益短缺。",
            "zh": "驻守边境的骑兵常年需要从邻近的草原补充战马。当地牧民对内地出产的茶叶需求很大。长期以来，各地驻军都在指定的边市用茶叶向牧民换取马匹。\\n\\n如今，民间茶商深入草原，在马群抵达边市之前就买走了最好的马匹。随着愿意按官定比价交易的牧民逐渐减少，茶叶开始在边境仓库里积压，驻军的战马却日益短缺。",
            "raw_en": "The cavalry stationed along the frontier depends on the herds of the neighbouring grasslands for fresh mounts. Tea from the interior is highly prized among the herders, and for generations the garrisons have traded it for horses at designated frontier markets.\\n\\nPrivate merchants now carry tea deep into the grasslands and buy up the best horses before the herds reach the markets. As fewer herders accept the official rate of exchange, the army's tea reserves grow even as its supply of remounts dwindles.",
            "en": "The cavalry stationed along the frontier depends on the herds of the neighbouring grasslands for fresh mounts. Tea from the interior is highly prized among the herders, and for generations the garrisons have traded it for horses at designated frontier markets.\\n\\nPrivate merchants now carry tea deep into the grasslands and buy up the best horses before the herds reach the markets. As fewer herders accept the official rate of exchange, the army's tea reserves grow even as its supply of remounts dwindles."
          },
          "condition": ""
        }
      ],
      "historical_info": {
        "key": "sol_obs_dhe.7.historical_info",
        "raw_zh": "中国历代王朝曾用茶叶向边境各地换取马匹。明朝设立茶马司管理交易，并试图阻止茶叶经未经许可的渠道流出。",
        "zh": "中国历代王朝曾用茶叶向边境各地换取马匹。明朝设立茶马司管理交易，并试图阻止茶叶经未经许可的渠道流出。",
        "raw_en": "Chinese states used tea to procure horses from frontier communities for centuries. Under the Ming, tea-horse offices supervised the exchange and tried to keep tea out of unauthorized channels.",
        "en": "Chinese states used tea to procure horses from frontier communities for centuries. Under the Ming, tea-horse offices supervised the exchange and tried to keep tea out of unauthorized channels."
      },
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/icons/trade_goods/illustrations/icon_goods_tea.dds",
      "illustration": "",
      "dynamic_historical_event": {
        "tags": [
          "MNG",
          "MCH",
          "CHI",
          "YUA"
        ],
        "from": "1360.1.1",
        "to": "1836.1.1",
        "monthly_chance": "5"
      },
      "firing_sources": [
        {
          "kind": "dhe",
          "chain": [
            "dynamic_historical_event"
          ],
          "guards": [],
          "dispatch": "dynamic_historical_event = {\n    tag = MNG\n    tag = MCH\n    tag = CHI\n    tag = YUA\n    from = 1360.1.1\n    to = 1836.1.1\n    monthly_chance = 5\n}",
          "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
          "line_number": 385
        }
      ],
      "raw": "sol_obs_dhe.7 = {\n    type = country_event\n    title = sol_obs_dhe.7.title\n    desc = sol_obs_dhe.7.desc\n    historical_info = sol_obs_dhe.7.historical_info\n    outcome = neutral\n    fire_only_once = yes\n    image = \"gfx/interface/icons/trade_goods/illustrations/icon_goods_tea.dds\"\n    dynamic_historical_event = {\n        tag = MNG\n        tag = MCH\n        tag = CHI\n        tag = YUA\n        from = 1360.1.1\n        to = 1836.1.1\n        monthly_chance = 5\n    }\n    trigger = {\n        OR = {\n            tag = MNG\n            tag = YUA\n            AND = {\n                has_or_had_tag = MCH\n                dynamic_historical_event_fired = flavor_mch.17\n            }\n        }\n        sol_obs_incumbent = 2\n        any_owned_location = { count >= 5 raw_material ?= goods:tea }\n        OR = {\n            any_owned_location = {\n                OR = {\n                    region = region:mongolia_region\n                    region = region:tibet_region\n                    region = region:steppes_region\n                }\n            }\n            any_owned_location = {\n                any_neighbor_location = {\n                    is_land = yes\n                    OR = {\n                        region = region:mongolia_region\n                        region = region:tibet_region\n                        region = region:steppes_region\n                    }\n                }\n            }\n        }\n    }\n    option = {\n        name = sol_obs_dhe.7.a\n        historical_option = yes\n        ai_will_select = { value = 75 }\n        unlock_government_reform_effect = { type = sol_obs_tea_horse_bureau }\n        sol_obs_dhe_move_mercantilist = yes\n    }\n    option = {\n        name = sol_obs_dhe.7.b\n        ai_will_select = { value = 25 }\n        unlock_estate_privilege_effect = { type = sol_obs_free_tea_trade_charter }\n        sol_obs_dhe_move_free_trade = yes\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_dhe.7.a\n    historical_option = yes\n    ai_will_select = { value = 75 }\n    unlock_government_reform_effect = { type = sol_obs_tea_horse_bureau }\n    sol_obs_dhe_move_mercantilist = yes\n}",
          "name": {
            "key": "sol_obs_dhe.7.a",
            "raw_zh": "由茶马司管理这项贸易。",
            "zh": "由茶马司管理这项贸易。",
            "raw_en": "Put the horse trade under the bureau.",
            "en": "Put the horse trade under the bureau."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 75 }",
            "base": "75",
            "factors": []
          },
          "effects": [
            {
              "action": "unlock_government_reform_effect",
              "raw": "unlock_government_reform_effect = { type = sol_obs_tea_horse_bureau }",
              "value": "",
              "amount": "",
              "target": "sol_obs_tea_horse_bureau",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_government_reform_effect",
                  "key": "sol_obs_tea_horse_bureau",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "sol_obs_dhe_move_mercantilist",
              "raw": "sol_obs_dhe_move_mercantilist = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "向重商主义移动10点。宗教改革时代以前，改为向传统经济移动10点。",
                "en": "Move 10 points toward Mercantilism, or toward Traditional Economy before the Age of Reformation"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_dhe_move_mercantilist"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_dhe_move_mercantilist_tt",
                "raw_zh": "向重商主义移动10点。宗教改革时代以前，改为向传统经济移动10点。",
                "zh": "向重商主义移动10点。宗教改革时代以前，改为向传统经济移动10点。",
                "raw_en": "Move 10 points toward Mercantilism, or toward Traditional Economy before the Age of Reformation",
                "en": "Move 10 points toward Mercantilism, or toward Traditional Economy before the Age of Reformation"
              }
            }
          ],
          "historical_option": true,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.7.b\n    ai_will_select = { value = 25 }\n    unlock_estate_privilege_effect = { type = sol_obs_free_tea_trade_charter }\n    sol_obs_dhe_move_free_trade = yes\n}",
          "name": {
            "key": "sol_obs_dhe.7.b",
            "raw_zh": "让茶商自行谈价。",
            "zh": "让茶商自行谈价。",
            "raw_en": "Let the merchants make their own deals.",
            "en": "Let the merchants make their own deals."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 25 }",
            "base": "25",
            "factors": []
          },
          "effects": [
            {
              "action": "unlock_estate_privilege_effect",
              "raw": "unlock_estate_privilege_effect = { type = sol_obs_free_tea_trade_charter }",
              "value": "",
              "amount": "",
              "target": "sol_obs_free_tea_trade_charter",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_estate_privilege_effect",
                  "key": "sol_obs_free_tea_trade_charter",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "sol_obs_dhe_move_free_trade",
              "raw": "sol_obs_dhe_move_free_trade = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "向自由贸易移动10点。宗教改革时代以前，改为向资本经济移动10点。",
                "en": "Move 10 points toward Free Trade, or toward Capital Economy before the Age of Reformation"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_dhe_move_free_trade"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_dhe_move_free_trade_tt",
                "raw_zh": "向自由贸易移动10点。宗教改革时代以前，改为向资本经济移动10点。",
                "zh": "向自由贸易移动10点。宗教改革时代以前，改为向资本经济移动10点。",
                "raw_en": "Move 10 points toward Free Trade, or toward Capital Economy before the Age of Reformation",
                "en": "Move 10 points toward Free Trade, or toward Capital Economy before the Age of Reformation"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "(tag = MNG 或 tag = YUA 或 (当前或曾用国标 = MCH 且 历史事件已发生 = flavor_mch.17))",
          "en": "(tag = MNG or tag = YUA or (has or had tag = MCH and dynamic historical event fired = flavor mch.17))"
        },
        {
          "zh": "主导饮品 = 茶",
          "en": "sol obs incumbent = tea"
        },
        {
          "zh": "存在自有地点 (数量 >= 5 · 原料 ?= 茶)",
          "en": "any owned location (count >= 5 · raw material ?= goods:tea)"
        },
        {
          "zh": "(存在自有地点 ((地区 = region:mongolia_region 或 地区 = region:tibet_region 或 地区 = region:steppes_region)) 或 存在自有地点 (存在相邻地点 (陆地 · (地区 = region:mongolia_region 或 地区 = region:tibet_region 或 地区 = region:steppes_region))))",
          "en": "(any owned location ((region = region:mongolia region or region = region:tibet region or region = region:steppes region)) or any owned location (any neighbor location (is land · (region = region:mongolia region or region = region:tibet region or region = region:steppes region))))"
        }
      ],
      "immediate_effects": [],
      "after_effects": [],
      "trigger": "trigger = {\n    OR = {\n        tag = MNG\n        tag = YUA\n        AND = {\n            has_or_had_tag = MCH\n            dynamic_historical_event_fired = flavor_mch.17\n        }\n    }\n    sol_obs_incumbent = 2\n    any_owned_location = { count >= 5 raw_material ?= goods:tea }\n    OR = {\n        any_owned_location = {\n            OR = {\n                region = region:mongolia_region\n                region = region:tibet_region\n                region = region:steppes_region\n            }\n        }\n        any_owned_location = {\n            any_neighbor_location = {\n                is_land = yes\n                OR = {\n                    region = region:mongolia_region\n                    region = region:tibet_region\n                    region = region:steppes_region\n                }\n            }\n        }\n    }\n}",
      "immediate": "",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": true,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
      "line_number": 377
    },
    {
      "id": "sol_obs_dhe.8",
      "namespace": "sol_obs_dhe",
      "category": "historical_dhe",
      "game_category": "",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_dhe.8.title",
        "raw_zh": "东方茶贸与《减税法案》危机",
        "zh": "东方茶贸与《减税法案》危机",
        "raw_en": "The Tea Smuggling Crisis",
        "en": "The Tea Smuggling Crisis"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_dhe.8.desc",
            "raw_zh": "饮茶已经成为全国各地许多家庭的日常习惯，海关记录的茶叶进口量却远远赶不上消费的增长。茶叶关税高昂，走私商即使付清从外国港口渡海和转运内陆的费用，仍能赚取丰厚的利润。\\n\\n走私茶叶从沿海渔村运往各地，连内陆腹地的杂货店也能常年买到。过去在公开拍卖会上大批购茶的经销商，如今成了合法进口商的竞争对手。",
            "zh": "饮茶已经成为全国各地许多家庭的日常习惯，海关记录的茶叶进口量却远远赶不上消费的增长。茶叶关税高昂，走私商即使付清从外国港口渡海和转运内陆的费用，仍能赚取丰厚的利润。\\n\\n走私茶叶从沿海渔村运往各地，连内陆腹地的杂货店也能常年买到。过去在公开拍卖会上大批购茶的经销商，如今成了合法进口商的竞争对手。",
            "raw_en": "Tea has become a daily necessity in households throughout the country, yet the customs returns show little of the growth in consumption. Heavy duties leave smugglers a handsome profit even after they have paid for passage from foreign ports and carriage inland.\\n\\nFrom the fishing villages along the coast, a thriving trade in untaxed tea now reaches grocers far into the interior. Merchants at the public auctions find themselves competing with the very dealers who once bought their stocks.",
            "en": "Tea has become a daily necessity in households throughout the country, yet the customs returns show little of the growth in consumption. Heavy duties leave smugglers a handsome profit even after they have paid for passage from foreign ports and carriage inland.\\n\\nFrom the fishing villages along the coast, a thriving trade in untaxed tea now reaches grocers far into the interior. Merchants at the public auctions find themselves competing with the very dealers who once bought their stocks."
          },
          "condition": ""
        }
      ],
      "historical_info": {
        "key": "sol_obs_dhe.8.historical_info",
        "raw_zh": "英国在1784年通过《减税法案》，大幅削减茶税，以压缩走私利润。政府提高窗户税来弥补收入损失。",
        "zh": "英国在1784年通过《减税法案》，大幅削减茶税，以压缩走私利润。政府提高窗户税来弥补收入损失。",
        "raw_en": "Britain's Commutation Act of 1784 cut tea duties sharply to make smuggling less profitable. Higher taxes on windows were used to make up revenue.",
        "en": "Britain's Commutation Act of 1784 cut tea duties sharply to make smuggling less profitable. Higher taxes on windows were used to make up revenue."
      },
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/icons/trade_goods/illustrations/icon_goods_tea.dds",
      "illustration": "",
      "dynamic_historical_event": {
        "tags": [
          "ENG",
          "GBR",
          "NED",
          "HOL"
        ],
        "from": "1550.1.1",
        "to": "1836.1.1",
        "monthly_chance": "5"
      },
      "firing_sources": [
        {
          "kind": "dhe",
          "chain": [
            "dynamic_historical_event"
          ],
          "guards": [],
          "dispatch": "dynamic_historical_event = {\n    tag = ENG\n    tag = GBR\n    tag = NED\n    tag = HOL\n    from = 1550.1.1\n    to = 1836.1.1\n    monthly_chance = 5\n}",
          "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
          "line_number": 448
        }
      ],
      "raw": "sol_obs_dhe.8 = {\n    type = country_event\n    title = sol_obs_dhe.8.title\n    desc = sol_obs_dhe.8.desc\n    historical_info = sol_obs_dhe.8.historical_info\n    outcome = neutral\n    fire_only_once = yes\n    image = \"gfx/interface/icons/trade_goods/illustrations/icon_goods_tea.dds\"\n    dynamic_historical_event = {\n        tag = ENG\n        tag = GBR\n        tag = NED\n        tag = HOL\n        from = 1550.1.1\n        to = 1836.1.1\n        monthly_chance = 5\n    }\n    trigger = {\n        has_variable = sol_obs_outcome_tea\n        var:sol_obs_outcome_tea ?= 1\n        capital ?= { continent = continent:europe }\n        NOT = {\n            any_owned_location = { raw_material ?= goods:tea }\n        }\n    }\n    immediate = {\n        random_country = {\n            limit = {\n                AND = {\n                    is_subject = no\n                    this != root\n                    capital ?= {\n                        continent = continent:asia\n                    }\n                    any_owned_location = {\n                        raw_material ?= goods:tea\n                        continent = continent:asia\n                    }\n                    NOT = { is_at_war_with = root }\n                }\n            }\n            save_scope_as = tea_rival\n        }\n    }\n    option = {\n        name = sol_obs_dhe.8.a\n        historical_option = yes\n        ai_will_select = { value = 75 }\n        unlock_parliament_issue_effect = { type = sol_obs_commutation_act }\n        sol_obs_dhe_move_free_trade = yes\n    }\n    option = {\n        name = sol_obs_dhe.8.b\n        ai_will_select = {\n            value = 25\n            if = {\n                limit = {\n                    scope:tea_rival ?= {\n                        AND = {\n                            is_subject = no\n                            this != root\n                            capital ?= {\n                                continent = continent:asia\n                            }\n                            any_owned_location = {\n                                raw_material ?= goods:tea\n                                continent = continent:asia\n                            }\n                            NOT = { is_at_war_with = root }\n                        }\n                        current_age_or_later = { age = age_3_discovery }\n                    }\n                }\n                subtract = 12.5\n            }\n        }\n        change_gold_effect = { scale = 6 }\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_severe_penalty }\n    }\n    option = {\n        name = sol_obs_dhe.8.c\n        trigger = {\n            scope:tea_rival ?= {\n                AND = {\n                    is_subject = no\n                    this != root\n                    capital ?= {\n                        continent = continent:asia\n                    }\n                    any_owned_location = {\n                        raw_material ?= goods:tea\n                        continent = continent:asia\n                    }\n                    NOT = { is_at_war_with = root }\n                }\n                current_age_or_later = { age = age_3_discovery }\n            }\n        }\n        ai_will_select = { value = 12.5 }\n        add_casus_belli = { target = scope:tea_rival type = casus_belli:cb_trade_conflict }\n        change_societal_value = { type = outward_vs_inward value = societal_value_move_to_left }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_dhe.8.a\n    historical_option = yes\n    ai_will_select = { value = 75 }\n    unlock_parliament_issue_effect = { type = sol_obs_commutation_act }\n    sol_obs_dhe_move_free_trade = yes\n}",
          "name": {
            "key": "sol_obs_dhe.8.a",
            "raw_zh": "把茶税削减案提交议会。",
            "zh": "把茶税削减案提交议会。",
            "raw_en": "Put the duty cut before Parliament.",
            "en": "Put the duty cut before Parliament."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 75 }",
            "base": "75",
            "factors": []
          },
          "effects": [
            {
              "action": "unlock_parliament_issue_effect",
              "raw": "unlock_parliament_issue_effect = { type = sol_obs_commutation_act }",
              "value": "",
              "amount": "",
              "target": "sol_obs_commutation_act",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_parliament_issue_effect",
                  "key": "sol_obs_commutation_act",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "sol_obs_dhe_move_free_trade",
              "raw": "sol_obs_dhe_move_free_trade = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "向自由贸易移动10点。宗教改革时代以前，改为向资本经济移动10点。",
                "en": "Move 10 points toward Free Trade, or toward Capital Economy before the Age of Reformation"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_dhe_move_free_trade"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_dhe_move_free_trade_tt",
                "raw_zh": "向自由贸易移动10点。宗教改革时代以前，改为向资本经济移动10点。",
                "zh": "向自由贸易移动10点。宗教改革时代以前，改为向资本经济移动10点。",
                "raw_en": "Move 10 points toward Free Trade, or toward Capital Economy before the Age of Reformation",
                "en": "Move 10 points toward Free Trade, or toward Capital Economy before the Age of Reformation"
              }
            }
          ],
          "historical_option": true,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.8.b\n    ai_will_select = {\n        value = 25\n        if = {\n            limit = {\n                scope:tea_rival ?= {\n                    AND = {\n                        is_subject = no\n                        this != root\n                        capital ?= {\n                            continent = continent:asia\n                        }\n                        any_owned_location = {\n                            raw_material ?= goods:tea\n                            continent = continent:asia\n                        }\n                        NOT = { is_at_war_with = root }\n                    }\n                    current_age_or_later = { age = age_3_discovery }\n                }\n            }\n            subtract = 12.5\n        }\n    }\n    change_gold_effect = { scale = 6 }\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_severe_penalty }\n}",
          "name": {
            "key": "sol_obs_dhe.8.b",
            "raw_zh": "查扣货物，收缴罚金。",
            "zh": "查扣货物，收缴罚金。",
            "raw_en": "Seize the cargoes and collect the fines.",
            "en": "Seize the cargoes and collect the fines."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = {\n    value = 25\n    if = {\n        limit = {\n            scope:tea_rival ?= {\n                AND = {\n                    is_subject = no\n                    this != root\n                    capital ?= {\n                        continent = continent:asia\n                    }\n                    any_owned_location = {\n                        raw_material ?= goods:tea\n                        continent = continent:asia\n                    }\n                    NOT = { is_at_war_with = root }\n                }\n                current_age_or_later = { age = age_3_discovery }\n            }\n        }\n        subtract = 12.5\n    }\n}",
            "base": "25",
            "factors": [
              {
                "operations": [
                  "subtract = 12.5"
                ],
                "condition": "limit = {\n    scope:tea_rival ?= {\n        AND = {\n            is_subject = no\n            this != root\n            capital ?= {\n                continent = continent:asia\n            }\n            any_owned_location = {\n                raw_material ?= goods:tea\n                continent = continent:asia\n            }\n            NOT = { is_at_war_with = root }\n        }\n        current_age_or_later = { age = age_3_discovery }\n    }\n}"
              }
            ]
          },
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 6 }",
              "value": "6",
              "amount": "6",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +6",
                "en": "Gold scale +6"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_severe_penalty }",
              "value": "estate_satisfaction_severe_penalty",
              "amount": "-0.15",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.15",
                "en": "add estate satisfaction · burghers estate -0.15"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.8.c\n    trigger = {\n        scope:tea_rival ?= {\n            AND = {\n                is_subject = no\n                this != root\n                capital ?= {\n                    continent = continent:asia\n                }\n                any_owned_location = {\n                    raw_material ?= goods:tea\n                    continent = continent:asia\n                }\n                NOT = { is_at_war_with = root }\n            }\n            current_age_or_later = { age = age_3_discovery }\n        }\n    }\n    ai_will_select = { value = 12.5 }\n    add_casus_belli = { target = scope:tea_rival type = casus_belli:cb_trade_conflict }\n    change_societal_value = { type = outward_vs_inward value = societal_value_move_to_left }\n}",
          "name": {
            "key": "sol_obs_dhe.8.c",
            "raw_zh": "向海外茶叶供应国施压。",
            "zh": "向海外茶叶供应国施压。",
            "raw_en": "Press the suppliers overseas.",
            "en": "Press the suppliers overseas."
          },
          "trigger": "trigger = {\n    scope:tea_rival ?= {\n        AND = {\n            is_subject = no\n            this != root\n            capital ?= {\n                continent = continent:asia\n            }\n            any_owned_location = {\n                raw_material ?= goods:tea\n                continent = continent:asia\n            }\n            NOT = { is_at_war_with = root }\n        }\n        current_age_or_later = { age = age_3_discovery }\n    }\n}",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 12.5 }",
            "base": "12.5",
            "factors": []
          },
          "effects": [
            {
              "action": "add_casus_belli",
              "raw": "add_casus_belli = { target = scope:tea_rival type = casus_belli:cb_trade_conflict }",
              "value": "",
              "amount": "",
              "target": "cb_trade_conflict",
              "summary": {
                "zh": "获得贸易冲突宣战理由 → scope:tea_rival",
                "en": "Trade conflict casus belli → scope:tea_rival"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = outward_vs_inward value = societal_value_move_to_left }",
              "value": "societal_value_move_to_left",
              "amount": "-10",
              "target": "outward_vs_inward",
              "summary": {
                "zh": "社会价值观 · 外向 ↔ 内向 -10",
                "en": "change societal value · outward vs inward -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "存在 茶结局",
          "en": "Present · tea outcome"
        },
        {
          "zh": "茶结局 ?= 痴迷",
          "en": "tea outcome ?= Obsession"
        },
        {
          "zh": "首都 (大洲 = 欧洲)",
          "en": "capital (continent = continent:europe)"
        },
        {
          "zh": "非(存在自有地点 (原料 ?= 茶))",
          "en": "not (any owned location (raw material ?= goods:tea))"
        }
      ],
      "immediate_effects": [
        {
          "action": "save_scope_as",
          "raw": "save_scope_as = tea_rival",
          "value": "tea_rival",
          "amount": "tea_rival",
          "target": "",
          "summary": {
            "zh": "保存目标 tea_rival",
            "en": "save scope as tea_rival"
          },
          "context": [
            {
              "zh": "随机国家 ((附属国 = 否 且 当前对象 != 本国 且 首都 (大洲 = 亚洲) 且 存在自有地点 (原料 ?= 茶 · 大洲 = 亚洲) 且 非(交战对象 = 本国)))",
              "en": "random country ((is subject = no and this != root and capital (continent = continent:asia) and any owned location (raw material ?= goods:tea · continent = continent:asia) and not (is at war with = root)))"
            }
          ],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    has_variable = sol_obs_outcome_tea\n    var:sol_obs_outcome_tea ?= 1\n    capital ?= { continent = continent:europe }\n    NOT = {\n        any_owned_location = { raw_material ?= goods:tea }\n    }\n}",
      "immediate": "immediate = {\n    random_country = {\n        limit = {\n            AND = {\n                is_subject = no\n                this != root\n                capital ?= {\n                    continent = continent:asia\n                }\n                any_owned_location = {\n                    raw_material ?= goods:tea\n                    continent = continent:asia\n                }\n                NOT = { is_at_war_with = root }\n            }\n        }\n        save_scope_as = tea_rival\n    }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": true,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
      "line_number": 440
    },
    {
      "id": "sol_obs_dhe.9",
      "namespace": "sol_obs_dhe",
      "category": "historical_dhe",
      "game_category": "",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_dhe.9.title",
        "raw_zh": "弗吉尼亚\\\"棕色黄金\\\"",
        "zh": "弗吉尼亚\"棕色黄金\"",
        "raw_en": "Virginia's Brown Gold",
        "en": "Virginia's Brown Gold"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_dhe.9.desc",
            "raw_zh": "英格兰对烟草的需求改变了美洲殖民地的农业。种植园主沿着可通航的河流开垦土地，方便横渡大西洋的商船装运烟叶。原本用来供应当地粮食的农田，也逐渐改种了供出口的烟草。\\n\\n殖民地长期缺少硬币，商人开始用烟叶的磅数来计算债务。种植园主用下一季的收成作抵押能借到多少钱，如今取决于烟叶在英格兰的售价。",
            "zh": "英格兰对烟草的需求改变了美洲殖民地的农业。种植园主沿着可通航的河流开垦土地，方便横渡大西洋的商船装运烟叶。原本用来供应当地粮食的农田，也逐渐改种了供出口的烟草。\\n\\n殖民地长期缺少硬币，商人开始用烟叶的磅数来计算债务。种植园主用下一季的收成作抵押能借到多少钱，如今取决于烟叶在英格兰的售价。",
            "raw_en": "Demand for tobacco in England has transformed farming in the American colonies. Planters are clearing land along the navigable rivers, where ships can take on tobacco for the Atlantic crossing, and the cultivation of food crops is giving way to production for export.\\n\\nCoin remains scarce in the settlements. Merchants have begun to reckon debts in pounds of tobacco, and the price the leaf fetches in England now determines how much credit a planter can obtain against the coming harvest.",
            "en": "Demand for tobacco in England has transformed farming in the American colonies. Planters are clearing land along the navigable rivers, where ships can take on tobacco for the Atlantic crossing, and the cultivation of food crops is giving way to production for export.\\n\\nCoin remains scarce in the settlements. Merchants have begun to reckon debts in pounds of tobacco, and the price the leaf fetches in England now determines how much credit a planter can obtain against the coming harvest."
          },
          "condition": ""
        }
      ],
      "historical_info": {
        "key": "sol_obs_dhe.9.historical_info",
        "raw_zh": "17世纪10年代，约翰·罗尔夫在弗吉尼亚试种烟草，此后当地的商业化种植不断扩大。烟草后来还被用来缴税和偿还私人债务。",
        "zh": "17世纪10年代，约翰·罗尔夫在弗吉尼亚试种烟草，此后当地的商业化种植不断扩大。烟草后来还被用来缴税和偿还私人债务。",
        "raw_en": "Commercial tobacco cultivation expanded in Virginia after John Rolfe's early experiments in the 1610s. Tobacco later served as a means of payment for taxes and private debts.",
        "en": "Commercial tobacco cultivation expanded in Virginia after John Rolfe's early experiments in the 1610s. Tobacco later served as a means of payment for taxes and private debts."
      },
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/icons/trade_goods/illustrations/icon_goods_tobacco.dds",
      "illustration": "",
      "dynamic_historical_event": {
        "tags": [
          "ENG",
          "GBR"
        ],
        "from": "1480.1.1",
        "to": "1836.1.1",
        "monthly_chance": "5"
      },
      "firing_sources": [
        {
          "kind": "dhe",
          "chain": [
            "dynamic_historical_event"
          ],
          "guards": [],
          "dispatch": "dynamic_historical_event = {\n    tag = ENG\n    tag = GBR\n    from = 1480.1.1\n    to = 1836.1.1\n    monthly_chance = 5\n}",
          "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
          "line_number": 552
        }
      ],
      "raw": "sol_obs_dhe.9 = {\n    type = country_event\n    title = sol_obs_dhe.9.title\n    desc = sol_obs_dhe.9.desc\n    historical_info = sol_obs_dhe.9.historical_info\n    outcome = neutral\n    fire_only_once = yes\n    image = \"gfx/interface/icons/trade_goods/illustrations/icon_goods_tobacco.dds\"\n    dynamic_historical_event = {\n        tag = ENG\n        tag = GBR\n        from = 1480.1.1\n        to = 1836.1.1\n        monthly_chance = 5\n    }\n    trigger = {\n        current_age_or_later = { age = age_3_discovery }\n        capital ?= { continent = continent:europe }\n        sub_continent:north_america = {\n            any_location_in_sub_continent = {\n                count >= 2\n                is_land = yes\n                OR = {\n                    region = region:east_coast_region\n                    region = region:caribbean_region\n                }\n                owner ?= {\n                    OR = {\n                        this = root\n                        AND = {\n                            is_colonial_subject = yes\n                            overlord ?= root\n                        }\n                    }\n                }\n                NOR = {\n                    raw_material ?= goods:tobacco\n                }\n            }\n        }\n    }\n    option = {\n        name = sol_obs_dhe.9.a\n        historical_option = yes\n        ai_will_select = { value = 75 }\n        sol_obs_plant_virginia_tobacco = yes\n        unlock_estate_privilege_effect = { type = sol_obs_tobacco_currency_charter }\n    }\n    option = {\n        name = sol_obs_dhe.9.b\n        ai_will_select = { value = 25 }\n        sol_obs_discover_virginia_interior = yes\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_left }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_dhe.9.a\n    historical_option = yes\n    ai_will_select = { value = 75 }\n    sol_obs_plant_virginia_tobacco = yes\n    unlock_estate_privilege_effect = { type = sol_obs_tobacco_currency_charter }\n}",
          "name": {
            "key": "sol_obs_dhe.9.a",
            "raw_zh": "准许用烟草支付款项。",
            "zh": "准许用烟草支付款项。",
            "raw_en": "Recognize tobacco as payment.",
            "en": "Recognize tobacco as payment."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 75 }",
            "base": "75",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_plant_virginia_tobacco",
              "raw": "sol_obs_plant_virginia_tobacco = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "在北美东海岸或加勒比地区最多选三处合适的地点改种烟草",
                "en": "Convert up to 3 eligible locations on the East Coast or in the Caribbean to tobacco production"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_plant_virginia_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_plant_virginia_tobacco_tt",
                "raw_zh": "在北美东海岸或加勒比地区最多选三处合适的地点改种烟草",
                "zh": "在北美东海岸或加勒比地区最多选三处合适的地点改种烟草",
                "raw_en": "Convert up to 3 eligible locations on the East Coast or in the Caribbean to tobacco production",
                "en": "Convert up to 3 eligible locations on the East Coast or in the Caribbean to tobacco production"
              }
            },
            {
              "action": "unlock_estate_privilege_effect",
              "raw": "unlock_estate_privilege_effect = { type = sol_obs_tobacco_currency_charter }",
              "value": "",
              "amount": "",
              "target": "sol_obs_tobacco_currency_charter",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_estate_privilege_effect",
                  "key": "sol_obs_tobacco_currency_charter",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": true,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.9.b\n    ai_will_select = { value = 25 }\n    sol_obs_discover_virginia_interior = yes\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_left }\n}",
          "name": {
            "key": "sol_obs_dhe.9.b",
            "raw_zh": "先勘查内陆，再谈扩张。",
            "zh": "先勘查内陆，再谈扩张。",
            "raw_en": "Survey the interior before expanding.",
            "en": "Survey the interior before expanding."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 25 }",
            "base": "25",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_discover_virginia_interior",
              "raw": "sol_obs_discover_virginia_interior = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "探索北美东海岸以西的内陆地区",
                "en": "Discover inland areas west of the North American coast"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_discover_virginia_interior"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_discover_virginia_interior_tt",
                "raw_zh": "探索北美东海岸以西的内陆地区",
                "zh": "探索北美东海岸以西的内陆地区",
                "raw_en": "Discover inland areas west of the North American coast",
                "en": "Discover inland areas west of the North American coast"
              }
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_left }",
              "value": "societal_value_move_to_left",
              "amount": "-10",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 -10",
                "en": "change societal value · traditionalist vs innovative -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "所处时代不早于 地理大发现时代",
          "en": "current age or later age 3 discovery"
        },
        {
          "zh": "首都 (大洲 = 欧洲)",
          "en": "capital (continent = continent:europe)"
        },
        {
          "zh": "sub_continent:north_america (次大陆内地点 (数量 >= 2 · 陆地 · (地区 = region:east_coast_region 或 地区 = region:caribbean_region) · 所有者 ((当前对象 = 本国 或 (殖民附属国 且 宗主国 ?= 本国))) · 均不满足(原料 ?= 烟草)))",
          "en": "sub continent:north america (any location in sub continent (count >= 2 · is land · (region = region:east coast region or region = region:caribbean region) · owner ((this = root or (is colonial subject and overlord ?= root))) · not (raw material ?= goods:tobacco)))"
        }
      ],
      "immediate_effects": [],
      "after_effects": [],
      "trigger": "trigger = {\n    current_age_or_later = { age = age_3_discovery }\n    capital ?= { continent = continent:europe }\n    sub_continent:north_america = {\n        any_location_in_sub_continent = {\n            count >= 2\n            is_land = yes\n            OR = {\n                region = region:east_coast_region\n                region = region:caribbean_region\n            }\n            owner ?= {\n                OR = {\n                    this = root\n                    AND = {\n                        is_colonial_subject = yes\n                        overlord ?= root\n                    }\n                }\n            }\n            NOR = {\n                raw_material ?= goods:tobacco\n            }\n        }\n    }\n}",
      "immediate": "",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": true,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
      "line_number": 544
    },
    {
      "id": "sol_obs_dhe.10",
      "namespace": "sol_obs_dhe",
      "category": "historical_dhe",
      "game_category": "",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_dhe.10.title",
        "raw_zh": "崇祯严令禁烟",
        "zh": "崇祯严令禁烟",
        "raw_en": "The Imperial Tobacco Prohibition",
        "en": "The Imperial Tobacco Prohibition"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_dhe.10.desc",
            "raw_zh": "商人把从沿海港口传入的烟草沿着内地商路运到了边防驻地。士兵习惯在夜间值勤时吸烟驱寒，军营对烟草的需求促使沿线农民纷纷种起了烟草。商人把烟叶和军粮一起运往边境。\\n\\n各地守将报告，连看守火药库的士兵也养成了吸烟的习惯。随着各地驻军清查违反用火规定的行为，军中烟草贸易的规模逐渐引起了朝廷的关注。",
            "zh": "商人把从沿海港口传入的烟草沿着内地商路运到了边防驻地。士兵习惯在夜间值勤时吸烟驱寒，军营对烟草的需求促使沿线农民纷纷种起了烟草。商人把烟叶和军粮一起运往边境。\\n\\n各地守将报告，连看守火药库的士兵也养成了吸烟的习惯。随着各地驻军清查违反用火规定的行为，军中烟草贸易的规模逐渐引起了朝廷的关注。",
            "raw_en": "Since its introduction through the seaports, tobacco has spread along the inland trade routes to the frontier garrisons. Soldiers smoke to ward off the cold on night duty, and the demand from the camps has encouraged farmers along the supply routes to plant tobacco. Merchants send the leaf to the frontier alongside shipments of grain.\\n\\nCommanders report that the practice has spread even to the guards at the powder magazines. Attempts to enforce the rules against open flames have brought the extent of the tobacco trade within the army to the attention of the imperial court.",
            "en": "Since its introduction through the seaports, tobacco has spread along the inland trade routes to the frontier garrisons. Soldiers smoke to ward off the cold on night duty, and the demand from the camps has encouraged farmers along the supply routes to plant tobacco. Merchants send the leaf to the frontier alongside shipments of grain.\\n\\nCommanders report that the practice has spread even to the guards at the powder magazines. Attempts to enforce the rules against open flames have brought the extent of the tobacco trade within the army to the attention of the imperial court."
          },
          "condition": ""
        }
      ],
      "historical_info": {
        "key": "sol_obs_dhe.10.historical_info",
        "raw_zh": "明末，崇祯皇帝曾下令禁止烟草。禁令难以执行，清代仍有不少地方种植烟草，吸烟也持续流行。",
        "zh": "明末，崇祯皇帝曾下令禁止烟草。禁令难以执行，清代仍有不少地方种植烟草，吸烟也持续流行。",
        "raw_en": "The Chongzhen emperor tried to ban tobacco late in the Ming dynasty. The restrictions were difficult to enforce, and tobacco cultivation and consumption continued under the Qing.",
        "en": "The Chongzhen emperor tried to ban tobacco late in the Ming dynasty. The restrictions were difficult to enforce, and tobacco cultivation and consumption continued under the Qing."
      },
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/icons/trade_goods/illustrations/icon_goods_tobacco.dds",
      "illustration": "",
      "dynamic_historical_event": {
        "tags": [
          "MNG",
          "MCH",
          "CHI"
        ],
        "from": "1500.1.1",
        "to": "1836.1.1",
        "monthly_chance": "5"
      },
      "firing_sources": [
        {
          "kind": "dhe",
          "chain": [
            "dynamic_historical_event"
          ],
          "guards": [],
          "dispatch": "dynamic_historical_event = {\n    tag = MNG\n    tag = MCH\n    tag = CHI\n    from = 1500.1.1\n    to = 1836.1.1\n    monthly_chance = 5\n}",
          "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
          "line_number": 608
        }
      ],
      "raw": "sol_obs_dhe.10 = {\n    type = country_event\n    title = sol_obs_dhe.10.title\n    desc = sol_obs_dhe.10.desc\n    historical_info = sol_obs_dhe.10.historical_info\n    outcome = neutral\n    fire_only_once = yes\n    image = \"gfx/interface/icons/trade_goods/illustrations/icon_goods_tobacco.dds\"\n    dynamic_historical_event = {\n        tag = MNG\n        tag = MCH\n        tag = CHI\n        from = 1500.1.1\n        to = 1836.1.1\n        monthly_chance = 5\n    }\n    trigger = {\n        OR = {\n            tag = MNG\n            AND = {\n                has_or_had_tag = MCH\n                dynamic_historical_event_fired = flavor_mch.17\n            }\n        }\n        num_locations >= 40\n        NOT = { has_variable = sol_obs_outcome_tobacco }\n        OR = {\n            sol_obs_country_visible_tobacco = yes\n            sol_obs_hot20_tobacco > 0\n        }\n    }\n    option = {\n        name = sol_obs_dhe.10.a\n        historical_option = yes\n        ai_will_select = { value = 75 }\n        sol_obs_change_stance_tobacco = { value = -40 }\n        unlock_cabinet_action_effect = { type = sol_obs_enforce_tobacco_ban }\n    }\n    option = {\n        name = sol_obs_dhe.10.b\n        ai_will_select = { value = 25 }\n        sol_obs_change_stance_tobacco = { value = 25 }\n        unlock_estate_privilege_effect = { type = sol_obs_frontier_tobacco_levy }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_dhe.10.a\n    historical_option = yes\n    ai_will_select = { value = 75 }\n    sol_obs_change_stance_tobacco = { value = -40 }\n    unlock_cabinet_action_effect = { type = sol_obs_enforce_tobacco_ban }\n}",
          "name": {
            "key": "sol_obs_dhe.10.a",
            "raw_zh": "下令禁烟。",
            "zh": "下令禁烟。",
            "raw_en": "Issue the prohibition.",
            "en": "Issue the prohibition."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 75 }",
            "base": "75",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_change_stance_tobacco",
              "raw": "sol_obs_change_stance_tobacco = { value = -40 }",
              "value": "-40",
              "amount": "-40",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 40",
                "en": "Decrease tobacco [sol_obs_stance|e] by 40 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TOBACCO_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "unlock_cabinet_action_effect",
              "raw": "unlock_cabinet_action_effect = { type = sol_obs_enforce_tobacco_ban }",
              "value": "",
              "amount": "",
              "target": "sol_obs_enforce_tobacco_ban",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_cabinet_action_effect",
                  "key": "sol_obs_enforce_tobacco_ban",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": true,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.10.b\n    ai_will_select = { value = 25 }\n    sol_obs_change_stance_tobacco = { value = 25 }\n    unlock_estate_privilege_effect = { type = sol_obs_frontier_tobacco_levy }\n}",
          "name": {
            "key": "sol_obs_dhe.10.b",
            "raw_zh": "在边境对烟草征税。",
            "zh": "在边境对烟草征税。",
            "raw_en": "Collect a levy at the frontier.",
            "en": "Collect a levy at the frontier."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 25 }",
            "base": "25",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_change_stance_tobacco",
              "raw": "sol_obs_change_stance_tobacco = { value = 25 }",
              "value": "25",
              "amount": "25",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 25",
                "en": "Increase tobacco [sol_obs_stance|e] by 25 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TOBACCO_GLOBAL",
                "raw_zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "unlock_estate_privilege_effect",
              "raw": "unlock_estate_privilege_effect = { type = sol_obs_frontier_tobacco_levy }",
              "value": "",
              "amount": "",
              "target": "sol_obs_frontier_tobacco_levy",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_estate_privilege_effect",
                  "key": "sol_obs_frontier_tobacco_levy",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "(tag = MNG 或 (当前或曾用国标 = MCH 且 历史事件已发生 = flavor_mch.17))",
          "en": "(tag = MNG or (has or had tag = MCH and dynamic historical event fired = flavor mch.17))"
        },
        {
          "zh": "地点数 >= 40",
          "en": "num locations >= 40"
        },
        {
          "zh": "烟草结局尚未确定",
          "en": "tobacco outcome unsettled"
        },
        {
          "zh": "(烟草局势可见 或 烟草热度 ≥20 的地点数 > 0)",
          "en": "(tobacco situation visible or tobacco locations at heat ≥20 > 0)"
        }
      ],
      "immediate_effects": [],
      "after_effects": [],
      "trigger": "trigger = {\n    OR = {\n        tag = MNG\n        AND = {\n            has_or_had_tag = MCH\n            dynamic_historical_event_fired = flavor_mch.17\n        }\n    }\n    num_locations >= 40\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    OR = {\n        sol_obs_country_visible_tobacco = yes\n        sol_obs_hot20_tobacco > 0\n    }\n}",
      "immediate": "",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": true,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
      "line_number": 600
    },
    {
      "id": "sol_obs_dhe.11",
      "namespace": "sol_obs_dhe",
      "category": "historical_dhe",
      "game_category": "",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_dhe.11.title",
        "raw_zh": "皇家烟草专卖局",
        "zh": "皇家烟草专卖局",
        "raw_en": "The Royal Tobacco Monopoly",
        "en": "The Royal Tobacco Monopoly"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_dhe.11.desc",
            "raw_zh": "宫廷里流行吸鼻烟，城镇居民也越来越喜欢用烟斗吸烟。烟草已经成为国内利润最丰厚的商品之一。烟叶从仓库运到磨制鼻烟的作坊，再送往各地店铺，沿途几经转手，价格不断上涨。\\n\\n王室在边境向进口烟叶征收关税。烟叶一旦通过海关，加工和销售带来的大部分收益就落入了商人手中，国库从中得到的额外收入却很有限。",
            "zh": "宫廷里流行吸鼻烟，城镇居民也越来越喜欢用烟斗吸烟。烟草已经成为国内利润最丰厚的商品之一。烟叶从仓库运到磨制鼻烟的作坊，再送往各地店铺，沿途几经转手，价格不断上涨。\\n\\n王室在边境向进口烟叶征收关税。烟叶一旦通过海关，加工和销售带来的大部分收益就落入了商人手中，国库从中得到的额外收入却很有限。",
            "raw_en": "The fashion for snuff at court and the growing popularity of pipe smoking in the towns have made tobacco one of the most profitable articles of trade in the realm. A succession of dealers handles the leaf on its way from the warehouses to the mills and shops.\\n\\nThe Crown draws a duty on tobacco at the frontier. Once the leaf has passed the customs houses, however, the considerable increase in its value through processing and sale yields little further revenue to the treasury.",
            "en": "The fashion for snuff at court and the growing popularity of pipe smoking in the towns have made tobacco one of the most profitable articles of trade in the realm. A succession of dealers handles the leaf on its way from the warehouses to the mills and shops.\\n\\nThe Crown draws a duty on tobacco at the frontier. Once the leaf has passed the customs houses, however, the considerable increase in its value through processing and sale yields little further revenue to the treasury."
          },
          "condition": ""
        }
      ],
      "historical_info": {
        "key": "sol_obs_dhe.11.historical_info",
        "raw_zh": "多个欧洲君主国曾通过烟草专卖获取收入。法国于1674年建立王室烟草专卖制度，哈布斯堡王朝后来也通过专卖筹集收入。",
        "zh": "多个欧洲君主国曾通过烟草专卖获取收入。法国于1674年建立王室烟草专卖制度，哈布斯堡王朝后来也通过专卖筹集收入。",
        "raw_en": "Several European monarchies monopolized tobacco revenue. France established a royal tobacco monopoly in 1674, and the Habsburgs later used their own monopoly to raise revenue.",
        "en": "Several European monarchies monopolized tobacco revenue. France established a royal tobacco monopoly in 1674, and the Habsburgs later used their own monopoly to raise revenue."
      },
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/icons/trade_goods/illustrations/icon_goods_tobacco.dds",
      "illustration": "",
      "dynamic_historical_event": {
        "tags": [
          "FRA",
          "HAB",
          "PRU",
          "BRA"
        ],
        "from": "1550.1.1",
        "to": "1836.1.1",
        "monthly_chance": "5"
      },
      "firing_sources": [
        {
          "kind": "dhe",
          "chain": [
            "dynamic_historical_event"
          ],
          "guards": [],
          "dispatch": "dynamic_historical_event = {\n    tag = FRA\n    tag = HAB\n    tag = PRU\n    tag = BRA\n    from = 1550.1.1\n    to = 1836.1.1\n    monthly_chance = 5\n}",
          "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
          "line_number": 654
        }
      ],
      "raw": "sol_obs_dhe.11 = {\n    type = country_event\n    title = sol_obs_dhe.11.title\n    desc = sol_obs_dhe.11.desc\n    historical_info = sol_obs_dhe.11.historical_info\n    outcome = neutral\n    fire_only_once = yes\n    image = \"gfx/interface/icons/trade_goods/illustrations/icon_goods_tobacco.dds\"\n    dynamic_historical_event = {\n        tag = FRA\n        tag = HAB\n        tag = PRU\n        tag = BRA\n        from = 1550.1.1\n        to = 1836.1.1\n        monthly_chance = 5\n    }\n    trigger = {\n        current_age_or_later = { age = age_4_reformation }\n        capital ?= { continent = continent:europe }\n        government_type = government_type:monarchy\n        num_locations >= 25\n        OR = {\n            sol_obs_display_hot20_share_tobacco >= 0.30\n            var:sol_obs_outcome_tobacco ?= 1\n        }\n    }\n    option = {\n        name = sol_obs_dhe.11.a\n        historical_option = yes\n        ai_will_select = { value = 75 }\n        unlock_government_reform_effect = { type = sol_obs_royal_tobacco_monopoly }\n        change_gold_effect = { scale = 6 }\n    }\n    option = {\n        name = sol_obs_dhe.11.b\n        ai_will_select = { value = 25 }\n        unlock_estate_privilege_effect = { type = sol_obs_free_tobacco_market }\n        change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_move_to_right }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_dhe.11.a\n    historical_option = yes\n    ai_will_select = { value = 75 }\n    unlock_government_reform_effect = { type = sol_obs_royal_tobacco_monopoly }\n    change_gold_effect = { scale = 6 }\n}",
          "name": {
            "key": "sol_obs_dhe.11.a",
            "raw_zh": "将烟草贸易收归王室专营。",
            "zh": "将烟草贸易收归王室专营。",
            "raw_en": "Reserve the trade for the Crown.",
            "en": "Reserve the trade for the Crown."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 75 }",
            "base": "75",
            "factors": []
          },
          "effects": [
            {
              "action": "unlock_government_reform_effect",
              "raw": "unlock_government_reform_effect = { type = sol_obs_royal_tobacco_monopoly }",
              "value": "",
              "amount": "",
              "target": "sol_obs_royal_tobacco_monopoly",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_government_reform_effect",
                  "key": "sol_obs_royal_tobacco_monopoly",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 6 }",
              "value": "6",
              "amount": "6",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +6",
                "en": "Gold scale +6"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": true,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.11.b\n    ai_will_select = { value = 25 }\n    unlock_estate_privilege_effect = { type = sol_obs_free_tobacco_market }\n    change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_move_to_right }\n}",
          "name": {
            "key": "sol_obs_dhe.11.b",
            "raw_zh": "允许商人自由买卖。",
            "zh": "允许商人自由买卖。",
            "raw_en": "Keep the market open.",
            "en": "Keep the market open."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 25 }",
            "base": "25",
            "factors": []
          },
          "effects": [
            {
              "action": "unlock_estate_privilege_effect",
              "raw": "unlock_estate_privilege_effect = { type = sol_obs_free_tobacco_market }",
              "value": "",
              "amount": "",
              "target": "sol_obs_free_tobacco_market",
              "summary": {
                "zh": "解锁",
                "en": "Unlock"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_estate_privilege_effect",
                  "key": "sol_obs_free_tobacco_market",
                  "duration": {},
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_move_to_right }",
              "value": "societal_value_move_to_right",
              "amount": "10",
              "target": "mercantilism_vs_free_trade",
              "summary": {
                "zh": "社会价值观 · 重商 ↔ 自由贸易 +10",
                "en": "change societal value · mercantilism vs free trade +10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "所处时代不早于 宗教改革时代",
          "en": "current age or later age 4 reformation"
        },
        {
          "zh": "首都 (大洲 = 欧洲)",
          "en": "capital (continent = continent:europe)"
        },
        {
          "zh": "政体 = 君主制",
          "en": "government type = government type:monarchy"
        },
        {
          "zh": "地点数 >= 25",
          "en": "num locations >= 25"
        },
        {
          "zh": "(烟草热度 ≥20 占比 >= 30% 或 烟草结局 ?= 痴迷)",
          "en": "(tobacco share at heat ≥20 >= 30% or tobacco outcome ?= Obsession)"
        }
      ],
      "immediate_effects": [],
      "after_effects": [],
      "trigger": "trigger = {\n    current_age_or_later = { age = age_4_reformation }\n    capital ?= { continent = continent:europe }\n    government_type = government_type:monarchy\n    num_locations >= 25\n    OR = {\n        sol_obs_display_hot20_share_tobacco >= 0.30\n        var:sol_obs_outcome_tobacco ?= 1\n    }\n}",
      "immediate": "",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": true,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
      "line_number": 646
    },
    {
      "id": "sol_obs_dhe.12",
      "namespace": "sol_obs_dhe",
      "category": "historical_dhe",
      "game_category": "",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_dhe.12.title",
        "raw_zh": "沙皇割鼻禁烟令",
        "zh": "沙皇割鼻禁烟令",
        "raw_en": "The Devil's Weed and the Moscow Fires",
        "en": "The Devil's Weed and the Moscow Fires"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_dhe.12.desc",
            "raw_zh": "莫斯科和俄国其他城镇的木屋密集相连，一场大火几小时内就能烧毁整个教区。最近接连发生火灾，东正教神职人员认为，日益盛行的吸烟习惯是引起火灾的主要原因之一。\\n\\n教士们一向把吸烟视为罪过。如今，他们在请愿书中强调吸烟引发的火灾会危及全城居民，要求对吸烟者施以严厉的肉刑，其中包括割鼻。",
            "zh": "莫斯科和俄国其他城镇的木屋密集相连，一场大火几小时内就能烧毁整个教区。最近接连发生火灾，东正教神职人员认为，日益盛行的吸烟习惯是引起火灾的主要原因之一。\\n\\n教士们一向把吸烟视为罪过。如今，他们在请愿书中强调吸烟引发的火灾会危及全城居民，要求对吸烟者施以严厉的肉刑，其中包括割鼻。",
            "raw_en": "In Moscow and the other towns of the Russian lands, closely built wooden houses allow a fire to consume whole parishes in a matter of hours. In the wake of a series of fires, the Orthodox clergy have laid much of the blame on the growing custom of smoking tobacco.\\n\\nThe clergy have long condemned smoking as a sin. Their petitions now cite the danger to entire towns in support of a demand for severe corporal punishment, including the slitting of offenders' nostrils.",
            "en": "In Moscow and the other towns of the Russian lands, closely built wooden houses allow a fire to consume whole parishes in a matter of hours. In the wake of a series of fires, the Orthodox clergy have laid much of the blame on the growing custom of smoking tobacco.\\n\\nThe clergy have long condemned smoking as a sin. Their petitions now cite the danger to entire towns in support of a demand for severe corporal punishment, including the slitting of offenders' nostrils."
          },
          "condition": ""
        }
      ],
      "historical_info": {
        "key": "sol_obs_dhe.12.historical_info",
        "raw_zh": "17世纪，莫斯科国家曾多次限制烟草。《1649年法典》规定，违反烟草禁令者可被处以严厉的肉刑，包括割鼻。",
        "zh": "17世纪，莫斯科国家曾多次限制烟草。《1649年法典》规定，违反烟草禁令者可被处以严厉的肉刑，包括割鼻。",
        "raw_en": "Seventeenth-century Muscovy repeatedly restricted tobacco. The law code of 1649 prescribed severe corporal punishment for tobacco offenses, including mutilation.",
        "en": "Seventeenth-century Muscovy repeatedly restricted tobacco. The law code of 1649 prescribed severe corporal punishment for tobacco offenses, including mutilation."
      },
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/icons/trade_goods/illustrations/icon_goods_tobacco.dds",
      "illustration": "",
      "dynamic_historical_event": {
        "tags": [
          "MOS",
          "RUS",
          "NOV"
        ],
        "from": "1500.1.1",
        "to": "1836.1.1",
        "monthly_chance": "5"
      },
      "firing_sources": [
        {
          "kind": "dhe",
          "chain": [
            "dynamic_historical_event"
          ],
          "guards": [],
          "dispatch": "dynamic_historical_event = {\n    tag = MOS\n    tag = RUS\n    tag = NOV\n    from = 1500.1.1\n    to = 1836.1.1\n    monthly_chance = 5\n}",
          "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
          "line_number": 696
        }
      ],
      "raw": "sol_obs_dhe.12 = {\n    type = country_event\n    title = sol_obs_dhe.12.title\n    desc = sol_obs_dhe.12.desc\n    historical_info = sol_obs_dhe.12.historical_info\n    outcome = neutral\n    fire_only_once = yes\n    image = \"gfx/interface/icons/trade_goods/illustrations/icon_goods_tobacco.dds\"\n    dynamic_historical_event = {\n        tag = MOS\n        tag = RUS\n        tag = NOV\n        from = 1500.1.1\n        to = 1836.1.1\n        monthly_chance = 5\n    }\n    trigger = {\n        religion = religion:orthodox\n        NOT = { var:sol_obs_outcome_tobacco ?= 1 }\n        OR = {\n            sol_obs_country_visible_tobacco = yes\n            capital ?= {\n                market ?= {\n                    OR = { is_produced_in_market = goods:tobacco is_traded_in_market = goods:tobacco }\n                }\n            }\n        }\n    }\n    option = {\n        name = sol_obs_dhe.12.a\n        historical_option = yes\n        ai_will_select = { value = 75 }\n        sol_obs_change_stance_tobacco = { value = -40 }\n        sol_obs_grant_orthodox_tobacco_ban = yes\n    }\n    option = {\n        name = sol_obs_dhe.12.b\n        ai_will_select = { value = 25 }\n        sol_obs_change_stance_tobacco = { value = 25 }\n        add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_severe_penalty }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_dhe.12.a\n    historical_option = yes\n    ai_will_select = { value = 75 }\n    sol_obs_change_stance_tobacco = { value = -40 }\n    sol_obs_grant_orthodox_tobacco_ban = yes\n}",
          "name": {
            "key": "sol_obs_dhe.12.a",
            "raw_zh": "支持教士的主张，严禁烟草。",
            "zh": "支持教士的主张，严禁烟草。",
            "raw_en": "Back the clergy and enforce the ban.",
            "en": "Back the clergy and enforce the ban."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 75 }",
            "base": "75",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_change_stance_tobacco",
              "raw": "sol_obs_change_stance_tobacco = { value = -40 }",
              "value": "-40",
              "amount": "-40",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 40",
                "en": "Decrease tobacco [sol_obs_stance|e] by 40 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TOBACCO_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "sol_obs_grant_orthodox_tobacco_ban",
              "raw": "sol_obs_grant_orthodox_tobacco_ban = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "解锁并立即授予东正教禁烟令特权",
                "en": "Unlock and grant the Orthodox Tobacco Prohibition privilege"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "unlock_estate_privilege_effect",
                  "key": "sol_obs_orthodox_tobacco_ban",
                  "duration": {},
                  "guards": [],
                  "via": "sol_obs_grant_orthodox_tobacco_ban"
                },
                {
                  "action": "grant_estate_privilege",
                  "key": "sol_obs_orthodox_tobacco_ban",
                  "duration": {},
                  "guards": [
                    "limit = {\n    NOT = { has_estate_privilege = estate_privilege:sol_obs_orthodox_tobacco_ban }\n}"
                  ],
                  "via": "sol_obs_grant_orthodox_tobacco_ban"
                }
              ],
              "scripts": [
                "sol_obs_grant_orthodox_tobacco_ban"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_grant_orthodox_tobacco_ban_tt",
                "raw_zh": "解锁并立即授予东正教禁烟令特权",
                "zh": "解锁并立即授予东正教禁烟令特权",
                "raw_en": "Unlock and grant the Orthodox Tobacco Prohibition privilege",
                "en": "Unlock and grant the Orthodox Tobacco Prohibition privilege"
              }
            }
          ],
          "historical_option": true,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.12.b\n    ai_will_select = { value = 25 }\n    sol_obs_change_stance_tobacco = { value = 25 }\n    add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_severe_penalty }\n}",
          "name": {
            "key": "sol_obs_dhe.12.b",
            "raw_zh": "现有的法令已经够多了。",
            "zh": "现有的法令已经够多了。",
            "raw_en": "We have enough laws already.",
            "en": "We have enough laws already."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 25 }",
            "base": "25",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_change_stance_tobacco",
              "raw": "sol_obs_change_stance_tobacco = { value = 25 }",
              "value": "25",
              "amount": "25",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 25",
                "en": "Increase tobacco [sol_obs_stance|e] by 25 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TOBACCO_GLOBAL",
                "raw_zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_severe_penalty }",
              "value": "estate_satisfaction_severe_penalty",
              "amount": "-0.15",
              "target": "clergy_estate",
              "summary": {
                "zh": "阶层满意度 · 教士 -0.15",
                "en": "add estate satisfaction · clergy estate -0.15"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "宗教 = 东正教",
          "en": "religion = religion:orthodox"
        },
        {
          "zh": "非(烟草结局 ?= 痴迷)",
          "en": "not (tobacco outcome ?= Obsession)"
        },
        {
          "zh": "(烟草局势可见 或 首都 (市场 ((市场生产 = 烟草 或 市场交易 = 烟草))))",
          "en": "(tobacco situation visible or capital (market ((is produced in market = goods:tobacco or is traded in market = goods:tobacco))))"
        }
      ],
      "immediate_effects": [],
      "after_effects": [],
      "trigger": "trigger = {\n    religion = religion:orthodox\n    NOT = { var:sol_obs_outcome_tobacco ?= 1 }\n    OR = {\n        sol_obs_country_visible_tobacco = yes\n        capital ?= {\n            market ?= {\n                OR = { is_produced_in_market = goods:tobacco is_traded_in_market = goods:tobacco }\n            }\n        }\n    }\n}",
      "immediate": "",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": true,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
      "line_number": 688
    },
    {
      "id": "sol_obs_dhe.13",
      "namespace": "sol_obs_dhe",
      "category": "historical_dhe",
      "game_category": "",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_dhe.13.title",
        "raw_zh": "彼得大帝解禁诏书",
        "zh": "彼得大帝解禁诏书",
        "raw_en": "The Westernizer's Tobacco Decree",
        "en": "The Westernizer's Tobacco Decree"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_dhe.13.desc",
            "raw_zh": "俄国长期限制烟草买卖，海关很难从这项利润丰厚的对外贸易中取得收入。随着俄国与西欧各港口的商业往来日益密切，外国商人开始争取向俄国市场独家供应烟草的权利。\\n\\n商人为取得这项特权，愿意每年向国库支付一笔巨款。宫廷中主张仿效西欧推行改革的人开始根据这份报价估算，教士们长期支持的禁烟令每年让国库损失了多少收入。",
            "zh": "俄国长期限制烟草买卖，海关很难从这项利润丰厚的对外贸易中取得收入。随着俄国与西欧各港口的商业往来日益密切，外国商人开始争取向俄国市场独家供应烟草的权利。\\n\\n商人为取得这项特权，愿意每年向国库支付一笔巨款。宫廷中主张仿效西欧推行改革的人开始根据这份报价估算，教士们长期支持的禁烟令每年让国库损失了多少收入。",
            "raw_en": "Restrictions on tobacco have kept a lucrative branch of the western trade largely beyond the reach of the Russian customs service. As commercial ties with the ports of western Europe grow closer, foreign merchants are seeking the exclusive right to supply the Russian market with tobacco.\\n\\nIn return for the concession, the merchants have offered the treasury a substantial annual payment. At court, advocates of reform along western lines now have a measure of how much revenue the state loses each year under the prohibition long defended by the clergy.",
            "en": "Restrictions on tobacco have kept a lucrative branch of the western trade largely beyond the reach of the Russian customs service. As commercial ties with the ports of western Europe grow closer, foreign merchants are seeking the exclusive right to supply the Russian market with tobacco.\\n\\nIn return for the concession, the merchants have offered the treasury a substantial annual payment. At court, advocates of reform along western lines now have a measure of how much revenue the state loses each year under the prohibition long defended by the clergy."
          },
          "condition": ""
        }
      ],
      "historical_info": {
        "key": "sol_obs_dhe.13.historical_info",
        "raw_zh": "17世纪末，彼得一世取消了莫斯科国家的烟草禁令。1698年，英国商人取得了向俄国供应烟草的合同。",
        "zh": "17世纪末，彼得一世取消了莫斯科国家的烟草禁令。1698年，英国商人取得了向俄国供应烟草的合同。",
        "raw_en": "Peter I reversed Muscovy's prohibition on tobacco in the late seventeenth century. In 1698, English merchants obtained a contract to supply tobacco to Russia.",
        "en": "Peter I reversed Muscovy's prohibition on tobacco in the late seventeenth century. In 1698, English merchants obtained a contract to supply tobacco to Russia."
      },
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/icons/trade_goods/illustrations/icon_goods_tobacco.dds",
      "illustration": "",
      "dynamic_historical_event": {
        "tags": [
          "MOS",
          "RUS",
          "NOV"
        ],
        "from": "1600.1.1",
        "to": "1836.1.1",
        "monthly_chance": "5"
      },
      "firing_sources": [
        {
          "kind": "dhe",
          "chain": [
            "dynamic_historical_event"
          ],
          "guards": [],
          "dispatch": "dynamic_historical_event = {\n    tag = MOS\n    tag = RUS\n    tag = NOV\n    from = 1600.1.1\n    to = 1836.1.1\n    monthly_chance = 5\n}",
          "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
          "line_number": 739
        }
      ],
      "raw": "sol_obs_dhe.13 = {\n    type = country_event\n    title = sol_obs_dhe.13.title\n    desc = sol_obs_dhe.13.desc\n    historical_info = sol_obs_dhe.13.historical_info\n    outcome = neutral\n    fire_only_once = yes\n    image = \"gfx/interface/icons/trade_goods/illustrations/icon_goods_tobacco.dds\"\n    dynamic_historical_event = {\n        tag = MOS\n        tag = RUS\n        tag = NOV\n        from = 1600.1.1\n        to = 1836.1.1\n        monthly_chance = 5\n    }\n    trigger = {\n        current_age_or_later = { age = age_5_absolutism }\n        OR = {\n            has_variable = sol_obs_rus_tobacco_banned\n            has_estate_privilege = estate_privilege:sol_obs_orthodox_tobacco_ban\n            var:sol_obs_outcome_tobacco ?= -1\n            var:sol_obs_policy_tobacco ?= -1\n        }\n    }\n    option = {\n        name = sol_obs_dhe.13.a\n        historical_option = yes\n        ai_will_select = { value = 75 }\n        sol_obs_overturn_tobacco_rejection = yes\n        change_gold_effect = { scale = 6 }\n    }\n    option = {\n        name = sol_obs_dhe.13.b\n        ai_will_select = { value = 25 }\n        add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_severe_bonus }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_left }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_dhe.13.a\n    historical_option = yes\n    ai_will_select = { value = 75 }\n    sol_obs_overturn_tobacco_rejection = yes\n    change_gold_effect = { scale = 6 }\n}",
          "name": {
            "key": "sol_obs_dhe.13.a",
            "raw_zh": "解除禁令，准许烟草贸易。",
            "zh": "解除禁令，准许烟草贸易。",
            "raw_en": "Lift the ban and legalize the trade.",
            "en": "Lift the ban and legalize the trade."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 75 }",
            "base": "75",
            "factors": []
          },
          "effects": [
            {
              "action": "sol_obs_overturn_tobacco_rejection",
              "raw": "sol_obs_overturn_tobacco_rejection = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "解除烟草禁令，撤销烟草排斥结果，并清除我国地点已经达到上限的烟草疲劳",
                "en": "Lift the tobacco ban, reverse tobacco rejection and clear full tobacco fatigue in owned locations"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "revoke_estate_privilege",
                  "key": "sol_obs_orthodox_tobacco_ban",
                  "duration": {},
                  "guards": [
                    "limit = {\n    has_estate_privilege = estate_privilege:sol_obs_orthodox_tobacco_ban\n}"
                  ],
                  "via": "sol_obs_overturn_tobacco_rejection"
                },
                {
                  "action": "lock_estate_privilege_effect",
                  "key": "sol_obs_orthodox_tobacco_ban",
                  "duration": {},
                  "guards": [
                    "limit = {\n    has_unlocked_estate_privilege_trigger = { type = sol_obs_orthodox_tobacco_ban }\n}"
                  ],
                  "via": "sol_obs_overturn_tobacco_rejection"
                },
                {
                  "action": "remove_country_modifier",
                  "key": "sol_obs_tobacco_rejection_mod",
                  "duration": {},
                  "guards": [
                    "limit = {\n    has_country_modifier = sol_obs_tobacco_rejection_mod\n}"
                  ],
                  "via": "sol_obs_overturn_tobacco_rejection"
                },
                {
                  "action": "remove_country_modifier",
                  "key": "sol_obs_tobacco_restrict_mod",
                  "duration": {},
                  "guards": [
                    "limit = {\n    has_country_modifier = sol_obs_tobacco_restrict_mod\n}"
                  ],
                  "via": "sol_obs_overturn_tobacco_rejection"
                },
                {
                  "action": "remove_country_modifier",
                  "key": "sol_obs_tobacco_restrict_mod",
                  "duration": {},
                  "guards": [
                    "limit = {\n    var:sol_obs_policy_tobacco ?= -1\n}",
                    "limit = {\n    has_country_modifier = sol_obs_tobacco_restrict_mod\n}"
                  ],
                  "via": "sol_obs_clear_policy_tobacco"
                },
                {
                  "action": "remove_country_modifier",
                  "key": "sol_obs_tobacco_promote_mod",
                  "duration": {},
                  "guards": [
                    "limit = {\n    var:sol_obs_policy_tobacco ?= -1\n}",
                    "limit = {\n    has_country_modifier = sol_obs_tobacco_promote_mod\n}"
                  ],
                  "via": "sol_obs_clear_policy_tobacco"
                }
              ],
              "scripts": [
                "sol_obs_overturn_tobacco_rejection",
                "sol_obs_clear_policy_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_overturn_tobacco_rejection_tt",
                "raw_zh": "解除烟草禁令，撤销烟草排斥结果，并清除我国地点已经达到上限的烟草疲劳",
                "zh": "解除烟草禁令，撤销烟草排斥结果，并清除我国地点已经达到上限的烟草疲劳",
                "raw_en": "Lift the tobacco ban, reverse tobacco rejection and clear full tobacco fatigue in owned locations",
                "en": "Lift the tobacco ban, reverse tobacco rejection and clear full tobacco fatigue in owned locations"
              }
            },
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 6 }",
              "value": "6",
              "amount": "6",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +6",
                "en": "Gold scale +6"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": true,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_dhe.13.b\n    ai_will_select = { value = 25 }\n    add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_severe_bonus }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_left }\n}",
          "name": {
            "key": "sol_obs_dhe.13.b",
            "raw_zh": "维持禁令。",
            "zh": "维持禁令。",
            "raw_en": "Uphold the prohibition.",
            "en": "Uphold the prohibition."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": {
            "kind": "ai_will_select",
            "raw": "ai_will_select = { value = 25 }",
            "base": "25",
            "factors": []
          },
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_severe_bonus }",
              "value": "estate_satisfaction_severe_bonus",
              "amount": "0.15",
              "target": "clergy_estate",
              "summary": {
                "zh": "阶层满意度 · 教士 +0.15",
                "en": "add estate satisfaction · clergy estate +0.15"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_move_to_left }",
              "value": "societal_value_move_to_left",
              "amount": "-10",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 -10",
                "en": "change societal value · traditionalist vs innovative -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "所处时代不早于 专制主义时代",
          "en": "current age or later age 5 absolutism"
        },
        {
          "zh": "(存在 俄国禁烟令 或 拥有特权 = estate_privilege:sol_obs_orthodox_tobacco_ban 或 烟草结局 ?= 排斥 或 烟草政策 ?= -1)",
          "en": "(Present · sol obs rus tobacco banned or has estate privilege = estate privilege:sol obs orthodox tobacco ban or tobacco outcome ?= Rejection or tobacco policy ?= -1)"
        }
      ],
      "immediate_effects": [],
      "after_effects": [],
      "trigger": "trigger = {\n    current_age_or_later = { age = age_5_absolutism }\n    OR = {\n        has_variable = sol_obs_rus_tobacco_banned\n        has_estate_privilege = estate_privilege:sol_obs_orthodox_tobacco_ban\n        var:sol_obs_outcome_tobacco ?= -1\n        var:sol_obs_policy_tobacco ?= -1\n    }\n}",
      "immediate": "",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": true,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_historical_events.txt",
      "line_number": 731
    },
    {
      "id": "sol_obs_gen.1",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_gen.1.title",
        "raw_zh": "港口的新货物",
        "zh": "港口的新货物",
        "raw_en": "New Cargo at the Wharves",
        "en": "New Cargo at the Wharves"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.1.desc",
            "raw_zh": "码头上，一袋货物突然裂开，浅绿色的豆子撒了一地。搬运工从没见过咖啡豆，看颜色以为是些不值钱的东西。等货主从磅秤旁边跑过来，他们已经把不少豆子扫进了排水沟。\\n\\n货主干脆在海关的棚子旁架起炭炉，烘起了咖啡豆。几位从首都来进货的店主闻到香味，停下来尝了尝煮好的咖啡。临走前，他们各要了一把豆子，仔细地缝进了钱袋里。",
            "zh": "码头上，一袋货物突然裂开，浅绿色的豆子撒了一地。搬运工从没见过咖啡豆，看颜色以为是些不值钱的东西。等货主从磅秤旁边跑过来，他们已经把不少豆子扫进了排水沟。\\n\\n货主干脆在海关的棚子旁架起炭炉，烘起了咖啡豆。几位从首都来进货的店主闻到香味，停下来尝了尝煮好的咖啡。临走前，他们各要了一把豆子，仔细地缝进了钱袋里。",
            "raw_en": "A torn sack on the wharf has afforded our porters their first sight of coffee. The pale beans looked so worthless that the men swept quite a few into the gutter before the owner came running from the scales.\\n\\nHe has since set up a brazier beside the customs shed. Drawn by the smell of roasting beans, several shopkeepers from the capital have stayed to taste the brew and gone home with samples sewn into their purses.",
            "en": "A torn sack on the wharf has afforded our porters their first sight of coffee. The pale beans looked so worthless that the men swept quite a few into the gutter before the owner came running from the scales.\\n\\nHe has since set up a brazier beside the customs shed. Drawn by the smell of roasting beans, several shopkeepers from the capital have stayed to taste the brew and gone home with samples sewn into their purses."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_coffee",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_ev_cd_coffee }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.1 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 71,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "咖啡局势可见",
              "en": "coffee situation visible"
            },
            {
              "zh": "咖啡结局尚未确定",
              "en": "coffee outcome unsettled"
            },
            {
              "zh": "咖啡事件冷却未生效",
              "en": "coffee event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.1 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.1.title\n    desc = sol_obs_gen.1.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_coffee = yes\n        NOT = { has_variable = sol_obs_outcome_coffee }\n        NOT = { has_variable = sol_obs_seen_coffee_1 }\n        has_ports = yes\n        sol_obs_display_hot20_share_coffee < 0.45\n        capital ?= { is_land = yes has_owner = yes }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n        set_variable = sol_obs_seen_coffee_1\n    }\n    option = {\n        name = sol_obs_gen.1.a\n        sol_obs_pulse_capital_coffee = { value = 12 }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.1.a\n    sol_obs_pulse_capital_coffee = { value = 12 }\n}",
          "name": {
            "key": "sol_obs_gen.1.a",
            "raw_zh": "那就看看大家喜不喜欢吧。",
            "zh": "那就看看大家喜不喜欢吧。",
            "raw_en": "Let us see what the city makes of it.",
            "en": "Let us see what the city makes of it."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_pulse_capital_coffee",
              "raw": "sol_obs_pulse_capital_coffee = { value = 12 }",
              "value": "12",
              "amount": "12",
              "target": "",
              "summary": {
                "zh": "首都咖啡[sol_obs_heat|e]提高 12",
                "en": "Increase coffee [sol_obs_heat|e] in the capital by 12"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_pulse_capital_coffee",
                "sol_obs_pulse_coffee",
                "sol_obs_commit_heat_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_PULSE_CAPITAL_COFFEE_GLOBAL",
                "raw_zh": "首都咖啡[sol_obs_heat|e]提高 $VALUE|0Y$",
                "zh": "首都咖啡[sol_obs_heat|e]提高 $VALUE|0Y$",
                "raw_en": "Increase coffee [sol_obs_heat|e] in the capital by $VALUE|0Y$",
                "en": "Increase coffee [sol_obs_heat|e] in the capital by $VALUE|0Y$"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "咖啡局势可见",
          "en": "coffee situation visible"
        },
        {
          "zh": "咖啡结局尚未确定",
          "en": "coffee outcome unsettled"
        },
        {
          "zh": "咖啡事件 1未处于已见状态",
          "en": "coffee event 1 not marked seen"
        },
        {
          "zh": "拥有港口",
          "en": "has ports"
        },
        {
          "zh": "咖啡热度 ≥20 占比 < 45%",
          "en": "coffee share at heat ≥20 < 45%"
        },
        {
          "zh": "首都 (陆地 · 有所有者)",
          "en": "capital (is land · has owner)"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_coffee = yes",
            "en": "set variable sol_obs_ev_cd_coffee = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_coffee_1",
          "value": "sol_obs_seen_coffee_1",
          "amount": "sol_obs_seen_coffee_1",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_coffee_1",
            "en": "set variable sol_obs_seen_coffee_1"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_seen_coffee_1 }\n    has_ports = yes\n    sol_obs_display_hot20_share_coffee < 0.45\n    capital ?= { is_land = yes has_owner = yes }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n    set_variable = sol_obs_seen_coffee_1\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 4
    },
    {
      "id": "sol_obs_gen.2",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_gen.2.title",
        "raw_zh": "宫廷的新时尚",
        "zh": "宫廷的新时尚",
        "raw_en": "A Novelty at Court",
        "en": "A Novelty at Court"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.2.desc",
            "raw_zh": "宫廷总管正在为下一场宴会排练上菜的顺序，发现端甜点的队伍里有个侍从提着一把冒热气的铜壶。几位年轻的廷臣请来一名外国厨师，让他照家乡的做法煮了一壶咖啡。\\n\\n礼仪官连忙叫停了排练，翻开手里的礼仪手册。给主桌上菜的人谁先走、谁跟在后面，书里都写得很清楚。等他抬起头，提咖啡壶的侍从已经走到了所有人前面，正站在主桌前的台阶下。",
            "zh": "宫廷总管正在为下一场宴会排练上菜的顺序，发现端甜点的队伍里有个侍从提着一把冒热气的铜壶。几位年轻的廷臣请来一名外国厨师，让他照家乡的做法煮了一壶咖啡。\\n\\n礼仪官连忙叫停了排练，翻开手里的礼仪手册。给主桌上菜的人谁先走、谁跟在后面，书里都写得很清楚。等他抬起头，提咖啡壶的侍从已经走到了所有人前面，正站在主桌前的台阶下。",
            "raw_en": "Rehearsing for the next feast, the steward found a servant carrying a steaming copper pot in the procession of the sweetmeats. Young courtiers had engaged a foreign cook to prepare coffee in the manner of his country.\\n\\nThe master of ceremonies called a halt. His book gives the precedence of every officer bearing dishes to the high table. The coffee bearer has now passed them all and stands at the very steps of the dais.",
            "en": "Rehearsing for the next feast, the steward found a servant carrying a steaming copper pot in the procession of the sweetmeats. Young courtiers had engaged a foreign cook to prepare coffee in the manner of his country.\\n\\nThe master of ceremonies called a halt. His book gives the precedence of every officer bearing dishes to the high table. The coffee bearer has now passed them all and stands at the very steps of the dais."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_coffee",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_ev_cd_coffee }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.2 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 72,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "咖啡局势可见",
              "en": "coffee situation visible"
            },
            {
              "zh": "咖啡结局尚未确定",
              "en": "coffee outcome unsettled"
            },
            {
              "zh": "咖啡事件冷却未生效",
              "en": "coffee event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.2 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.2.title\n    desc = sol_obs_gen.2.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_coffee = yes\n        NOT = { has_variable = sol_obs_outcome_coffee }\n        NOT = { has_variable = sol_obs_seen_coffee_2 }\n        sol_obs_display_hot20_share_coffee < 0.45\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:nobles_estate background = estate_type:nobles_estate }\n        set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n        set_variable = sol_obs_seen_coffee_2\n    }\n    option = {\n        name = sol_obs_gen.2.a\n        sol_obs_change_stance_coffee = { value = 15 }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }\n    }\n    option = {\n        name = sol_obs_gen.2.b\n        add_government_power = government_power_extreme_bonus\n        add_estate_satisfaction = { type = estate_type:nobles_estate value = estate_satisfaction_mild_penalty }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.2.a\n    sol_obs_change_stance_coffee = { value = 15 }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }\n}",
          "name": {
            "key": "sol_obs_gen.2.a",
            "raw_zh": "在宫廷中引入这种新风尚。",
            "zh": "在宫廷中引入这种新风尚。",
            "raw_en": "Introduce it at court.",
            "en": "Introduce it at court."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 15",
                "en": "Increase coffee [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 +5",
                "en": "change societal value · traditionalist vs innovative +5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.2.b\n    add_government_power = government_power_extreme_bonus\n    add_estate_satisfaction = { type = estate_type:nobles_estate value = estate_satisfaction_mild_penalty }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }\n}",
          "name": {
            "key": "sol_obs_gen.2.b",
            "raw_zh": "宫廷有宫廷的规矩，别搞这些花样。",
            "zh": "宫廷有宫廷的规矩，别搞这些花样。",
            "raw_en": "The court has its own traditions.",
            "en": "The court has its own traditions."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_government_power",
              "raw": "add_government_power = government_power_extreme_bonus",
              "value": "government_power_extreme_bonus",
              "amount": "10",
              "target": "",
              "summary": {
                "zh": "政府力量 +10",
                "en": "add government power +10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:nobles_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "nobles_estate",
              "summary": {
                "zh": "阶层满意度 · 贵族 -0.1",
                "en": "add estate satisfaction · nobles estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 -5",
                "en": "change societal value · traditionalist vs innovative -5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "咖啡局势可见",
          "en": "coffee situation visible"
        },
        {
          "zh": "咖啡结局尚未确定",
          "en": "coffee outcome unsettled"
        },
        {
          "zh": "咖啡事件 2未处于已见状态",
          "en": "coffee event 2 not marked seen"
        },
        {
          "zh": "咖啡热度 ≥20 占比 < 45%",
          "en": "coffee share at heat ≥20 < 45%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:nobles_estate background = estate_type:nobles_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 贵族",
            "en": "event illustration estate effect · nobles estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_coffee = yes",
            "en": "set variable sol_obs_ev_cd_coffee = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_coffee_2",
          "value": "sol_obs_seen_coffee_2",
          "amount": "sol_obs_seen_coffee_2",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_coffee_2",
            "en": "set variable sol_obs_seen_coffee_2"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_seen_coffee_2 }\n    sol_obs_display_hot20_share_coffee < 0.45\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:nobles_estate background = estate_type:nobles_estate }\n    set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n    set_variable = sol_obs_seen_coffee_2\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 33
    },
    {
      "id": "sol_obs_gen.3",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_gen.3.title",
        "raw_zh": "医生的争论",
        "zh": "医生的争论",
        "raw_en": "The Physicians' Debate",
        "en": "The Physicians' Debate"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.3.desc",
            "raw_zh": "城里一位名医最近印了本小册子，用一位学者的经历来说明咖啡的好处。过去，这位学者吃完晚饭就犯困，书上积了厚厚一层灰。自从开始每天喝咖啡，他常常在灯下读到天亮，听见家人起床才合上书。\\n\\n没过几天，书店里就摆出了另一位医生写的小册子，专门反驳这位名医。最后一页附了一张出诊账单，病人正是那位勤奋的学者。医生接连上门好几次，治的都是失眠。",
            "zh": "城里一位名医最近印了本小册子，用一位学者的经历来说明咖啡的好处。过去，这位学者吃完晚饭就犯困，书上积了厚厚一层灰。自从开始每天喝咖啡，他常常在灯下读到天亮，听见家人起床才合上书。\\n\\n没过几天，书店里就摆出了另一位医生写的小册子，专门反驳这位名医。最后一页附了一张出诊账单，病人正是那位勤奋的学者。医生接连上门好几次，治的都是失眠。",
            "raw_en": "An eminent physician has published an account of a scholar restored to his studies by a daily draught of coffee. Formerly overcome by sleep after supper, the fellow now reads by lamplight until the first stirrings of the household.\\n\\nA reply from a rival physician has appeared in the booksellers' stalls. Appended to it is a bill for repeated visits to the very same scholar, who has lately sought relief from a most obstinate wakefulness.",
            "en": "An eminent physician has published an account of a scholar restored to his studies by a daily draught of coffee. Formerly overcome by sleep after supper, the fellow now reads by lamplight until the first stirrings of the household.\\n\\nA reply from a rival physician has appeared in the booksellers' stalls. Appended to it is a bill for repeated visits to the very same scholar, who has lately sought relief from a most obstinate wakefulness."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_coffee",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_ev_cd_coffee }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.3 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 73,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "咖啡局势可见",
              "en": "coffee situation visible"
            },
            {
              "zh": "咖啡结局尚未确定",
              "en": "coffee outcome unsettled"
            },
            {
              "zh": "咖啡事件冷却未生效",
              "en": "coffee event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.3 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.3.title\n    desc = sol_obs_gen.3.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_coffee = yes\n        NOT = { has_variable = sol_obs_outcome_coffee }\n        NOT = { has_variable = sol_obs_seen_coffee_3 }\n        sol_obs_display_hot20_share_coffee < 0.50\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }\n        set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n        set_variable = sol_obs_seen_coffee_3\n    }\n    option = {\n        name = sol_obs_gen.3.a\n        sol_obs_change_stance_coffee = { value = 15 }\n    }\n    option = {\n        name = sol_obs_gen.3.b\n        sol_obs_change_stance_coffee = { value = -15 }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.3.a\n    sol_obs_change_stance_coffee = { value = 15 }\n}",
          "name": {
            "key": "sol_obs_gen.3.a",
            "raw_zh": "听起来不错，反正总比整天喝酒强。",
            "zh": "听起来不错，反正总比整天喝酒强。",
            "raw_en": "Sounds promising—surely better than drinking all day.",
            "en": "Sounds promising—surely better than drinking all day."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 15",
                "en": "Increase coffee [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.3.b\n    sol_obs_change_stance_coffee = { value = -15 }\n}",
          "name": {
            "key": "sol_obs_gen.3.b",
            "raw_zh": "为了健康着想，还是听从警告吧。",
            "zh": "为了健康着想，还是听从警告吧。",
            "raw_en": "Better heed the warnings for everyone's health.",
            "en": "Better heed the warnings for everyone's health."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 15",
                "en": "Decrease coffee [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "咖啡局势可见",
          "en": "coffee situation visible"
        },
        {
          "zh": "咖啡结局尚未确定",
          "en": "coffee outcome unsettled"
        },
        {
          "zh": "咖啡事件 3未处于已见状态",
          "en": "coffee event 3 not marked seen"
        },
        {
          "zh": "咖啡热度 ≥20 占比 < 50%",
          "en": "coffee share at heat ≥20 < 50%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 教士",
            "en": "event illustration estate effect · clergy estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_coffee = yes",
            "en": "set variable sol_obs_ev_cd_coffee = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_coffee_3",
          "value": "sol_obs_seen_coffee_3",
          "amount": "sol_obs_seen_coffee_3",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_coffee_3",
            "en": "set variable sol_obs_seen_coffee_3"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_seen_coffee_3 }\n    sol_obs_display_hot20_share_coffee < 0.50\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }\n    set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n    set_variable = sol_obs_seen_coffee_3\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 67
    },
    {
      "id": "sol_obs_gen.4",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_gen.4.title",
        "raw_zh": "资金外流",
        "zh": "资金外流",
        "raw_en": "Outflow of Coin",
        "en": "Outflow of Coin"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.4.desc",
            "raw_zh": "最近，钱币兑换商多了一笔好生意。每天都有咖啡商带着一袋袋银币上门，请他们用天平挑出分量最足的那些。国外的卖家收钱只看重量，银币磨掉了多少，买家就得补上多少。\\n\\n我国种不出咖啡，商人每下一笔新订单，就有一袋足重的银币流到国外。税务官抱怨说，现在收到的银币摊开来摆满一桌，连一枚边缘花纹完整的都很难找出来。",
            "zh": "最近，钱币兑换商多了一笔好生意。每天都有咖啡商带着一袋袋银币上门，请他们用天平挑出分量最足的那些。国外的卖家收钱只看重量，银币磨掉了多少，买家就得补上多少。\\n\\n我国种不出咖啡，商人每下一笔新订单，就有一袋足重的银币流到国外。税务官抱怨说，现在收到的银币摊开来摆满一桌，连一枚边缘花纹完整的都很难找出来。",
            "raw_en": "Our money changers do a brisk trade sorting out the heaviest silver pieces for the coffee merchants. Dealers abroad accept the coin by weight and make scant allowance for wear in circulation.\\n\\nAs no coffee grows on our soil, each fresh order sends another bag of good silver over the frontier. The collectors of our revenues now complain that scarcely a piece comes into their hands upon which the full rim can still be seen.",
            "en": "Our money changers do a brisk trade sorting out the heaviest silver pieces for the coffee merchants. Dealers abroad accept the coin by weight and make scant allowance for wear in circulation.\\n\\nAs no coffee grows on our soil, each fresh order sends another bag of good silver over the frontier. The collectors of our revenues now complain that scarcely a piece comes into their hands upon which the full rim can still be seen."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_coffee",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_ev_cd_coffee }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.4 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 74,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "咖啡局势可见",
              "en": "coffee situation visible"
            },
            {
              "zh": "咖啡结局尚未确定",
              "en": "coffee outcome unsettled"
            },
            {
              "zh": "咖啡事件冷却未生效",
              "en": "coffee event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.4 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.4.title\n    desc = sol_obs_gen.4.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_coffee = yes\n        NOT = { has_variable = sol_obs_outcome_coffee }\n        NOT = { has_variable = sol_obs_seen_coffee_4 }\n        sol_obs_display_hot20_share_coffee >= 0.25\n        NOT = { any_owned_location = { raw_material ?= goods:coffee } }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n        set_variable = sol_obs_seen_coffee_4\n    }\n    option = {\n        name = sol_obs_gen.4.a\n        change_gold_effect = { scale = 2 }\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n        if = {\n            limit = {\n                current_age_or_later = { age = age_4_reformation }\n            }\n            change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_left }\n        }\n        else = {\n            change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_right }\n        }\n    }\n    option = {\n        name = sol_obs_gen.4.b\n        sol_obs_change_stance_coffee = { value = -15 }\n    }\n    option = {\n        name = sol_obs_gen.4.c\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n        change_gold_effect = { scale = -2 }\n        if = {\n            limit = {\n                current_age_or_later = { age = age_4_reformation }\n            }\n            change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_right }\n        }\n        else = {\n            change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_left }\n        }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.4.a\n    change_gold_effect = { scale = 2 }\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n    if = {\n        limit = {\n            current_age_or_later = { age = age_4_reformation }\n        }\n        change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_left }\n    }\n    else = {\n        change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_right }\n    }\n}",
          "name": {
            "key": "sol_obs_gen.4.a",
            "raw_zh": "对这种进口商品加征关税。",
            "zh": "对这种进口商品加征关税。",
            "raw_en": "Tax the imports.",
            "en": "Tax the imports."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 2 }",
              "value": "2",
              "amount": "2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +2",
                "en": "Gold scale +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.1",
                "en": "add estate satisfaction · burghers estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "mercantilism_vs_free_trade",
              "summary": {
                "zh": "社会价值观 · 重商 ↔ 自由贸易 -5",
                "en": "change societal value · mercantilism vs free trade -5"
              },
              "context": [
                {
                  "zh": "若 (所处时代不早于 宗教改革时代)",
                  "en": "if (current age or later age 4 reformation)"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "capital_economy_vs_traditional_economy",
              "summary": {
                "zh": "社会价值观 · 资本经济 ↔ 传统经济 +5",
                "en": "change societal value · capital economy vs traditional economy +5"
              },
              "context": [
                {
                  "zh": "否则",
                  "en": "else"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.4.b\n    sol_obs_change_stance_coffee = { value = -15 }\n}",
          "name": {
            "key": "sol_obs_gen.4.b",
            "raw_zh": "鼓励民众减少在这方面的开销。",
            "zh": "鼓励民众减少在这方面的开销。",
            "raw_en": "Encourage people to spend less on it.",
            "en": "Encourage people to spend less on it."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 15",
                "en": "Decrease coffee [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.4.c\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n    change_gold_effect = { scale = -2 }\n    if = {\n        limit = {\n            current_age_or_later = { age = age_4_reformation }\n        }\n        change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_right }\n    }\n    else = {\n        change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_left }\n    }\n}",
          "name": {
            "key": "sol_obs_gen.4.c",
            "raw_zh": "别去干扰自由贸易。",
            "zh": "别去干扰自由贸易。",
            "raw_en": "Leave trade alone.",
            "en": "Leave trade alone."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }",
              "value": "estate_satisfaction_mild_bonus",
              "amount": "0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 +0.1",
                "en": "add estate satisfaction · burghers estate +0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = -2 }",
              "value": "-2",
              "amount": "-2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 -2",
                "en": "Gold scale -2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "mercantilism_vs_free_trade",
              "summary": {
                "zh": "社会价值观 · 重商 ↔ 自由贸易 +5",
                "en": "change societal value · mercantilism vs free trade +5"
              },
              "context": [
                {
                  "zh": "若 (所处时代不早于 宗教改革时代)",
                  "en": "if (current age or later age 4 reformation)"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "capital_economy_vs_traditional_economy",
              "summary": {
                "zh": "社会价值观 · 资本经济 ↔ 传统经济 -5",
                "en": "change societal value · capital economy vs traditional economy -5"
              },
              "context": [
                {
                  "zh": "否则",
                  "en": "else"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "咖啡局势可见",
          "en": "coffee situation visible"
        },
        {
          "zh": "咖啡结局尚未确定",
          "en": "coffee outcome unsettled"
        },
        {
          "zh": "咖啡事件 4未处于已见状态",
          "en": "coffee event 4 not marked seen"
        },
        {
          "zh": "咖啡热度 ≥20 占比 >= 25%",
          "en": "coffee share at heat ≥20 >= 25%"
        },
        {
          "zh": "非(存在自有地点 (原料 ?= 咖啡))",
          "en": "not (any owned location (raw material ?= goods:coffee))"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_coffee = yes",
            "en": "set variable sol_obs_ev_cd_coffee = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_coffee_4",
          "value": "sol_obs_seen_coffee_4",
          "amount": "sol_obs_seen_coffee_4",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_coffee_4",
            "en": "set variable sol_obs_seen_coffee_4"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_seen_coffee_4 }\n    sol_obs_display_hot20_share_coffee >= 0.25\n    NOT = { any_owned_location = { raw_material ?= goods:coffee } }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n    set_variable = sol_obs_seen_coffee_4\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 98
    },
    {
      "id": "sol_obs_gen.5",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_gen.5.title",
        "raw_zh": "市场短缺",
        "zh": "市场短缺",
        "raw_en": "Shortage in the Market",
        "en": "Shortage in the Market"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.5.desc",
            "raw_zh": "杂货店里烘咖啡豆的铁锅在炉子上挂了整整一星期，一直是凉的。今天早上，店主从一只储物箱底下翻出了一点存货。消息传开时，他连引火的木屑都还没点着，店门口就挤满了人。\\n\\n到了傍晚快关店时，咖啡豆的价钱还在不断上涨。附近作坊的几个工匠把各自吃早饭的钱凑在一起，合伙买了一份。把豆子倒进咖啡磨里，连底都没盖严。",
            "zh": "杂货店里烘咖啡豆的铁锅在炉子上挂了整整一星期，一直是凉的。今天早上，店主从一只储物箱底下翻出了一点存货。消息传开时，他连引火的木屑都还没点着，店门口就挤满了人。\\n\\n到了傍晚快关店时，咖啡豆的价钱还在不断上涨。附近作坊的几个工匠把各自吃早饭的钱凑在一起，合伙买了一份。把豆子倒进咖啡磨里，连底都没盖严。",
            "raw_en": "The iron pan in which the grocer roasts coffee has hung cold above the hearth for a week. Word that he had found a little stock in a bin brought a crowd to his door before he could put a light to the kindling.\\n\\nSo dear were the beans by the time the shutters came down that the journeymen from a neighbouring workshop pooled their breakfast money. Their purchase scarcely covered the bottom of the mill.",
            "en": "The iron pan in which the grocer roasts coffee has hung cold above the hearth for a week. Word that he had found a little stock in a bin brought a crowd to his door before he could put a light to the kindling.\\n\\nSo dear were the beans by the time the shutters came down that the journeymen from a neighbouring workshop pooled their breakfast money. Their purchase scarcely covered the bottom of the mill."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_coffee",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_ev_cd_coffee }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.5 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 75,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "咖啡局势可见",
              "en": "coffee situation visible"
            },
            {
              "zh": "咖啡结局尚未确定",
              "en": "coffee outcome unsettled"
            },
            {
              "zh": "咖啡事件冷却未生效",
              "en": "coffee event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.5 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.5.title\n    desc = sol_obs_gen.5.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_coffee = yes\n        NOT = { has_variable = sol_obs_outcome_coffee }\n        NOT = { has_variable = sol_obs_seen_coffee_5 }\n        sol_obs_display_market_demand_coffee > 0\n        sol_obs_display_market_fulfillment_coffee < 0.45\n        sol_obs_display_hot20_share_coffee >= 0.15\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:peasants_estate background = estate_type:peasants_estate }\n        set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n        set_variable = { name = sol_obs_seen_coffee_5 value = yes years = 15 }\n    }\n    option = {\n        name = sol_obs_gen.5.a\n        change_gold_effect = { scale = -2 }\n    }\n    option = {\n        name = sol_obs_gen.5.b\n        sol_obs_change_stance_coffee = { value = -15 }\n        add_estate_satisfaction = { type = estate_type:peasants_estate value = estate_satisfaction_mild_penalty }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.5.a\n    change_gold_effect = { scale = -2 }\n}",
          "name": {
            "key": "sol_obs_gen.5.a",
            "raw_zh": "由国库出资采购，稳住市场供应。",
            "zh": "由国库出资采购，稳住市场供应。",
            "raw_en": "Fund emergency purchases to steady the market.",
            "en": "Fund emergency purchases to steady the market."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = -2 }",
              "value": "-2",
              "amount": "-2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 -2",
                "en": "Gold scale -2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.5.b\n    sol_obs_change_stance_coffee = { value = -15 }\n    add_estate_satisfaction = { type = estate_type:peasants_estate value = estate_satisfaction_mild_penalty }\n}",
          "name": {
            "key": "sol_obs_gen.5.b",
            "raw_zh": "既然买不到，正好趁机戒了吧。",
            "zh": "既然买不到，正好趁机戒了吧。",
            "raw_en": "If it is out of stock, perhaps they can do without.",
            "en": "If it is out of stock, perhaps they can do without."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 15",
                "en": "Decrease coffee [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:peasants_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "peasants_estate",
              "summary": {
                "zh": "阶层满意度 · 农民 -0.1",
                "en": "add estate satisfaction · peasants estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "咖啡局势可见",
          "en": "coffee situation visible"
        },
        {
          "zh": "咖啡结局尚未确定",
          "en": "coffee outcome unsettled"
        },
        {
          "zh": "咖啡事件 5未处于已见状态",
          "en": "coffee event 5 not marked seen"
        },
        {
          "zh": "咖啡市场需求 > 0",
          "en": "coffee market demand > 0"
        },
        {
          "zh": "咖啡市场满足率 < 45%",
          "en": "coffee market fulfillment < 45%"
        },
        {
          "zh": "咖啡热度 ≥20 占比 >= 15%",
          "en": "coffee share at heat ≥20 >= 15%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:peasants_estate background = estate_type:peasants_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 农民",
            "en": "event illustration estate effect · peasants estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_coffee = yes",
            "en": "set variable sol_obs_ev_cd_coffee = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_seen_coffee_5 value = yes years = 15 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_coffee_5 = yes",
            "en": "set variable sol_obs_seen_coffee_5 = yes"
          },
          "context": [],
          "duration": {
            "years": "15"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_seen_coffee_5 }\n    sol_obs_display_market_demand_coffee > 0\n    sol_obs_display_market_fulfillment_coffee < 0.45\n    sol_obs_display_hot20_share_coffee >= 0.15\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:peasants_estate background = estate_type:peasants_estate }\n    set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n    set_variable = { name = sol_obs_seen_coffee_5 value = yes years = 15 }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 154
    },
    {
      "id": "sol_obs_gen.6",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_gen.6.title",
        "raw_zh": "产区的抢购潮",
        "zh": "产区的抢购潮",
        "raw_en": "Boom in the Producing Regions",
        "en": "Boom in the Producing Regions"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.6.desc",
            "raw_zh": "咖啡树高处的果子还是青的，外国买家已经带着一袋袋订金，骑马穿过了种植园。有些种植户光是这次预收的货款，就超过了去年一整年卖咖啡的收入。\\n\\n一名外国商行的采购员蹲在晾晒场上，用粉笔在石板上画下自家的标记。给国内各城镇供货的商人从平原一路骑马赶来，发现连留给下一批果子晾晒的那块空地都让人订走了。",
            "zh": "咖啡树高处的果子还是青的，外国买家已经带着一袋袋订金，骑马穿过了种植园。有些种植户光是这次预收的货款，就超过了去年一整年卖咖啡的收入。\\n\\n一名外国商行的采购员蹲在晾晒场上，用粉笔在石板上画下自家的标记。给国内各城镇供货的商人从平原一路骑马赶来，发现连留给下一批果子晾晒的那块空地都让人订走了。",
            "raw_en": "The berries high on our coffee trees are still green, yet buyers from abroad have already ridden through the plantations with bags of earnest money. Some growers have received more in advance than the whole of last year's crop brought them.\\n\\nIn the drying yards a foreign factor has chalked his mark on the paving stones. The dealers supplying our towns have ridden up from the plain to find even the space reserved for the next picking bespoken.",
            "en": "The berries high on our coffee trees are still green, yet buyers from abroad have already ridden through the plantations with bags of earnest money. Some growers have received more in advance than the whole of last year's crop brought them.\\n\\nIn the drying yards a foreign factor has chalked his mark on the paving stones. The dealers supplying our towns have ridden up from the plain to find even the space reserved for the next picking bespoken."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_coffee",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_ev_cd_coffee }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.6 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 76,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "咖啡局势可见",
              "en": "coffee situation visible"
            },
            {
              "zh": "咖啡结局尚未确定",
              "en": "coffee outcome unsettled"
            },
            {
              "zh": "咖啡事件冷却未生效",
              "en": "coffee event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.6 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.6.title\n    desc = sol_obs_gen.6.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_coffee = yes\n        NOT = { has_variable = sol_obs_outcome_coffee }\n        NOT = { has_variable = sol_obs_seen_coffee_6 }\n        any_owned_location = { raw_material ?= goods:coffee }\n        has_global_variable = sol_obs_world_hot_countries_coffee\n        global_var:sol_obs_world_hot_countries_coffee >= 3\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n        set_variable = sol_obs_seen_coffee_6\n    }\n    option = {\n        name = sol_obs_gen.6.a\n        change_gold_effect = { scale = 2 }\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n    }\n    option = {\n        name = sol_obs_gen.6.b\n        sol_obs_change_stance_coffee = { value = 15 }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.6.a\n    change_gold_effect = { scale = 2 }\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n}",
          "name": {
            "key": "sol_obs_gen.6.a",
            "raw_zh": "趁机多收一笔税款。",
            "zh": "趁机多收一笔税款。",
            "raw_en": "Take our share in taxes.",
            "en": "Take our share in taxes."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 2 }",
              "value": "2",
              "amount": "2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +2",
                "en": "Gold scale +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.1",
                "en": "add estate satisfaction · burghers estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.6.b\n    sol_obs_change_stance_coffee = { value = 15 }\n}",
          "name": {
            "key": "sol_obs_gen.6.b",
            "raw_zh": "引导更多货源转向国内销售。",
            "zh": "引导更多货源转向国内销售。",
            "raw_en": "Keep more of the supply for the home market.",
            "en": "Keep more of the supply for the home market."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 15",
                "en": "Increase coffee [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "咖啡局势可见",
          "en": "coffee situation visible"
        },
        {
          "zh": "咖啡结局尚未确定",
          "en": "coffee outcome unsettled"
        },
        {
          "zh": "咖啡事件 6未处于已见状态",
          "en": "coffee event 6 not marked seen"
        },
        {
          "zh": "存在自有地点 (原料 ?= 咖啡)",
          "en": "any owned location (raw material ?= goods:coffee)"
        },
        {
          "zh": "存在 咖啡全球热潮国家数",
          "en": "Present · coffee hot countries"
        },
        {
          "zh": "咖啡全球热潮国家数 >= 3",
          "en": "coffee hot countries >= 3"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_coffee = yes",
            "en": "set variable sol_obs_ev_cd_coffee = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_coffee_6",
          "value": "sol_obs_seen_coffee_6",
          "amount": "sol_obs_seen_coffee_6",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_coffee_6",
            "en": "set variable sol_obs_seen_coffee_6"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_seen_coffee_6 }\n    any_owned_location = { raw_material ?= goods:coffee }\n    has_global_variable = sol_obs_world_hot_countries_coffee\n    global_var:sol_obs_world_hot_countries_coffee >= 3\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n    set_variable = sol_obs_seen_coffee_6\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 188
    },
    {
      "id": "sol_obs_gen.7",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_gen.7.title",
        "raw_zh": "兴起的咖啡馆",
        "zh": "兴起的咖啡馆",
        "raw_en": "Rise of the Coffeehouses",
        "en": "Rise of the Coffeehouses"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.7.desc",
            "raw_zh": "市集的拱廊下新开了几家咖啡馆。花一杯咖啡的钱就能坐上整整一个下午，听刚从国外回来的商人聊旅途见闻。碰上有新信送到，还有人当场拆开，大声读给大家听。\\n\\n最近，法院的书记员也成了这里的常客。每天早上，楼上的法官还没入座，楼下广场的咖啡桌旁已经坐满了人。等到正式开庭，当天要审的案子在这里早就争论过好几轮了。",
            "zh": "市集的拱廊下新开了几家咖啡馆。花一杯咖啡的钱就能坐上整整一个下午，听刚从国外回来的商人聊旅途见闻。碰上有新信送到，还有人当场拆开，大声读给大家听。\\n\\n最近，法院的书记员也成了这里的常客。每天早上，楼上的法官还没入座，楼下广场的咖啡桌旁已经坐满了人。等到正式开庭，当天要审的案子在这里早就争论过好几轮了。",
            "raw_en": "Several coffeehouses have opened under the arcades of the market. For the price of a cup a man may sit all afternoon within earshot of merchants newly returned from abroad, and have the latest letters read aloud to him besides.\\n\\nThe habit has spread to the clerks of our courts. Long before the magistrate takes his seat of a morning, the day's cases have been argued at considerable length over coffee in the square below.",
            "en": "Several coffeehouses have opened under the arcades of the market. For the price of a cup a man may sit all afternoon within earshot of merchants newly returned from abroad, and have the latest letters read aloud to him besides.\\n\\nThe habit has spread to the clerks of our courts. Long before the magistrate takes his seat of a morning, the day's cases have been argued at considerable length over coffee in the square below."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_coffee",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_ev_cd_coffee }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.7 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 77,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "咖啡局势可见",
              "en": "coffee situation visible"
            },
            {
              "zh": "咖啡结局尚未确定",
              "en": "coffee outcome unsettled"
            },
            {
              "zh": "咖啡事件冷却未生效",
              "en": "coffee event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.7 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.7.title\n    desc = sol_obs_gen.7.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_coffee = yes\n        NOT = { has_variable = sol_obs_outcome_coffee }\n        NOT = { has_variable = sol_obs_seen_coffee_7 }\n        sol_obs_display_hot20_share_coffee >= 0.20\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n        set_variable = sol_obs_seen_coffee_7\n    }\n    option = {\n        name = sol_obs_gen.7.a\n        sol_obs_change_stance_coffee = { value = 15 }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }\n    }\n    option = {\n        name = sol_obs_gen.7.b\n        change_gold_effect = { scale = 2 }\n        add_government_power = government_power_extreme_penalty\n    }\n    option = {\n        name = sol_obs_gen.7.c\n        add_stability = stability_mild_bonus\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.7.a\n    sol_obs_change_stance_coffee = { value = 15 }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }\n}",
          "name": {
            "key": "sol_obs_gen.7.a",
            "raw_zh": "随他们去吧。",
            "zh": "随他们去吧。",
            "raw_en": "Let them be.",
            "en": "Let them be."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 15",
                "en": "Increase coffee [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 +5",
                "en": "change societal value · traditionalist vs innovative +5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.7.b\n    change_gold_effect = { scale = 2 }\n    add_government_power = government_power_extreme_penalty\n}",
          "name": {
            "key": "sol_obs_gen.7.b",
            "raw_zh": "颁发营业许可，顺便收点费用。",
            "zh": "颁发营业许可，顺便收点费用。",
            "raw_en": "Issue licenses and collect the fees.",
            "en": "Issue licenses and collect the fees."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 2 }",
              "value": "2",
              "amount": "2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +2",
                "en": "Gold scale +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_government_power",
              "raw": "add_government_power = government_power_extreme_penalty",
              "value": "government_power_extreme_penalty",
              "amount": "-10",
              "target": "",
              "summary": {
                "zh": "政府力量 -10",
                "en": "add government power -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.7.c\n    add_stability = stability_mild_bonus\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }\n}",
          "name": {
            "key": "sol_obs_gen.7.c",
            "raw_zh": "把这些聚众闲聊的场所管起来。",
            "zh": "把这些聚众闲聊的场所管起来。",
            "raw_en": "Crack down on these noisy gatherings.",
            "en": "Crack down on these noisy gatherings."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_stability",
              "raw": "add_stability = stability_mild_bonus",
              "value": "stability_mild_bonus",
              "amount": "7",
              "target": "",
              "summary": {
                "zh": "稳定度 +7",
                "en": "add stability +7"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.1",
                "en": "add estate satisfaction · burghers estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 -5",
                "en": "change societal value · traditionalist vs innovative -5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "咖啡局势可见",
          "en": "coffee situation visible"
        },
        {
          "zh": "咖啡结局尚未确定",
          "en": "coffee outcome unsettled"
        },
        {
          "zh": "咖啡事件 7未处于已见状态",
          "en": "coffee event 7 not marked seen"
        },
        {
          "zh": "咖啡热度 ≥20 占比 >= 20%",
          "en": "coffee share at heat ≥20 >= 20%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_coffee = yes",
            "en": "set variable sol_obs_ev_cd_coffee = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_coffee_7",
          "value": "sol_obs_seen_coffee_7",
          "amount": "sol_obs_seen_coffee_7",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_coffee_7",
            "en": "set variable sol_obs_seen_coffee_7"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_seen_coffee_7 }\n    sol_obs_display_hot20_share_coffee >= 0.20\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n    set_variable = sol_obs_seen_coffee_7\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 222
    },
    {
      "id": "sol_obs_gen.8",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_gen.8.title",
        "raw_zh": "道德批评",
        "zh": "道德批评",
        "raw_en": "Moral Criticism",
        "en": "Moral Criticism"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.8.desc",
            "raw_zh": "最近，许多城镇都在谈论一场布道。讲道的人算了一笔账，一名工匠每天早上要花一小时喝咖啡。把一年里这样浪费的时间加起来，够他给当地所有光脚的孩子各做一双鞋。\\n\\n制鞋行会的成员听了这番话尤其气愤。上次集会时，行会负责人当众念了一长串名字。名单上的女人都是已故鞋匠的妻子，丈夫去世后，她们就靠烘焙和出售咖啡豆维持生计。",
            "zh": "最近，许多城镇都在谈论一场布道。讲道的人算了一笔账，一名工匠每天早上要花一小时喝咖啡。把一年里这样浪费的时间加起来，够他给当地所有光脚的孩子各做一双鞋。\\n\\n制鞋行会的成员听了这番话尤其气愤。上次集会时，行会负责人当众念了一长串名字。名单上的女人都是已故鞋匠的妻子，丈夫去世后，她们就靠烘焙和出售咖啡豆维持生计。",
            "raw_en": "A sermon much repeated in our towns concerns the hour a craftsman loses every morning over his coffee. The preacher reckons that in a year a devout man might have shod all the barefoot children of his parish in the time thus squandered.\\n\\nThe guild of shoemakers took particular offence. At its last assembly the wardens read out the names of the widows of their fellows who earn their bread by roasting and selling coffee.",
            "en": "A sermon much repeated in our towns concerns the hour a craftsman loses every morning over his coffee. The preacher reckons that in a year a devout man might have shod all the barefoot children of his parish in the time thus squandered.\\n\\nThe guild of shoemakers took particular offence. At its last assembly the wardens read out the names of the widows of their fellows who earn their bread by roasting and selling coffee."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_coffee",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_ev_cd_coffee }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.8 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 78,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "咖啡局势可见",
              "en": "coffee situation visible"
            },
            {
              "zh": "咖啡结局尚未确定",
              "en": "coffee outcome unsettled"
            },
            {
              "zh": "咖啡事件冷却未生效",
              "en": "coffee event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.8 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.8.title\n    desc = sol_obs_gen.8.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_coffee = yes\n        NOT = { has_variable = sol_obs_outcome_coffee }\n        NOT = { has_variable = sol_obs_seen_coffee_8 }\n        sol_obs_display_hot20_share_coffee >= 0.30\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }\n        set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n        set_variable = sol_obs_seen_coffee_8\n    }\n    option = {\n        name = sol_obs_gen.8.a\n        add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_bonus }\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n        change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_left }\n    }\n    option = {\n        name = sol_obs_gen.8.b\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n        add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }\n        change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_right }\n    }\n    option = {\n        name = sol_obs_gen.8.c\n        sol_obs_change_stance_coffee = { value = -15 }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.8.a\n    add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_bonus }\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n    change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_left }\n}",
          "name": {
            "key": "sol_obs_gen.8.a",
            "raw_zh": "布道者说得有道理。",
            "zh": "布道者说得有道理。",
            "raw_en": "The preachers have a point.",
            "en": "The preachers have a point."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_bonus }",
              "value": "estate_satisfaction_mild_bonus",
              "amount": "0.1",
              "target": "clergy_estate",
              "summary": {
                "zh": "阶层满意度 · 教士 +0.1",
                "en": "add estate satisfaction · clergy estate +0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.1",
                "en": "add estate satisfaction · burghers estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "spiritualist_vs_humanist",
              "summary": {
                "zh": "社会价值观 · 宗教 ↔ 人文 -5",
                "en": "change societal value · spiritualist vs humanist -5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.8.b\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n    add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }\n    change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_right }\n}",
          "name": {
            "key": "sol_obs_gen.8.b",
            "raw_zh": "这只是正当生意，没什么可指责的。",
            "zh": "这只是正当生意，没什么可指责的。",
            "raw_en": "It is an honest trade; leave them alone.",
            "en": "It is an honest trade; leave them alone."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }",
              "value": "estate_satisfaction_mild_bonus",
              "amount": "0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 +0.1",
                "en": "add estate satisfaction · burghers estate +0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "clergy_estate",
              "summary": {
                "zh": "阶层满意度 · 教士 -0.1",
                "en": "add estate satisfaction · clergy estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "spiritualist_vs_humanist",
              "summary": {
                "zh": "社会价值观 · 宗教 ↔ 人文 +5",
                "en": "change societal value · spiritualist vs humanist +5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.8.c\n    sol_obs_change_stance_coffee = { value = -15 }\n}",
          "name": {
            "key": "sol_obs_gen.8.c",
            "raw_zh": "借这个机会给这股风潮降降温。",
            "zh": "借这个机会给这股风潮降降温。",
            "raw_en": "Use the outcry to cool the craze.",
            "en": "Use the outcry to cool the craze."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 15",
                "en": "Decrease coffee [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "咖啡局势可见",
          "en": "coffee situation visible"
        },
        {
          "zh": "咖啡结局尚未确定",
          "en": "coffee outcome unsettled"
        },
        {
          "zh": "咖啡事件 8未处于已见状态",
          "en": "coffee event 8 not marked seen"
        },
        {
          "zh": "咖啡热度 ≥20 占比 >= 30%",
          "en": "coffee share at heat ≥20 >= 30%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 教士",
            "en": "event illustration estate effect · clergy estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_coffee = yes",
            "en": "set variable sol_obs_ev_cd_coffee = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_coffee_8",
          "value": "sol_obs_seen_coffee_8",
          "amount": "sol_obs_seen_coffee_8",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_coffee_8",
            "en": "set variable sol_obs_seen_coffee_8"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_seen_coffee_8 }\n    sol_obs_display_hot20_share_coffee >= 0.30\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }\n    set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n    set_variable = sol_obs_seen_coffee_8\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 261
    },
    {
      "id": "sol_obs_gen.9",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_gen.9.title",
        "raw_zh": "管制下的走私",
        "zh": "管制下的走私",
        "raw_en": "Smuggling Under Restrictions",
        "en": "Smuggling Under Restrictions"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.9.desc",
            "raw_zh": "自从限制咖啡交易的规定生效，首都一条街上的面包师靠着夜间出租烤炉赚了不少钱。每到天黑，巷子里就飘起烘烤咖啡豆的香味，直到天亮第一批面包送进炉子，味道才慢慢散去。\\n\\n一个学徒把这件事报告给了巡夜队。他能准确说出每个检查员会在哪天晚上来巡视。每次有人要来，师傅都会交给他一笔钱，让他把钱藏在一块面包下面。",
            "zh": "自从限制咖啡交易的规定生效，首都一条街上的面包师靠着夜间出租烤炉赚了不少钱。每到天黑，巷子里就飘起烘烤咖啡豆的香味，直到天亮第一批面包送进炉子，味道才慢慢散去。\\n\\n一个学徒把这件事报告给了巡夜队。他能准确说出每个检查员会在哪天晚上来巡视。每次有人要来，师傅都会交给他一笔钱，让他把钱藏在一块面包下面。",
            "raw_en": "Since the restrictions on coffee took effect, bakers in one quarter of the capital have profited handsomely by hiring out their ovens after dark. The smell of roasting beans hangs about the lane until the first loaves go in at dawn.\\n\\nAn apprentice brought the matter to the notice of the watch. He could name the night each inspector made his rounds, for it fell to him to put the man's money under a loaf.",
            "en": "Since the restrictions on coffee took effect, bakers in one quarter of the capital have profited handsomely by hiring out their ovens after dark. The smell of roasting beans hangs about the lane until the first loaves go in at dawn.\\n\\nAn apprentice brought the matter to the notice of the watch. He could name the night each inspector made his rounds, for it fell to him to put the man's money under a loaf."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_coffee",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_ev_cd_coffee }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.9 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 79,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "咖啡局势可见",
              "en": "coffee situation visible"
            },
            {
              "zh": "咖啡结局尚未确定",
              "en": "coffee outcome unsettled"
            },
            {
              "zh": "咖啡事件冷却未生效",
              "en": "coffee event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.9 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.9.title\n    desc = sol_obs_gen.9.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_coffee = yes\n        NOT = { has_variable = sol_obs_outcome_coffee }\n        NOT = { has_variable = sol_obs_seen_coffee_9 }\n        sol_obs_display_policy_coffee = -1\n        sol_obs_display_hot20_share_coffee >= 0.15\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n        set_variable = { name = sol_obs_seen_coffee_9 value = yes years = 15 }\n    }\n    option = {\n        name = sol_obs_gen.9.a\n        sol_obs_switch_policy_ignore_coffee = yes\n        add_government_power = government_power_extreme_penalty\n    }\n    option = {\n        name = sol_obs_gen.9.b\n        sol_obs_change_stance_coffee = { value = -15 }\n        add_stability = stability_mild_penalty\n    }\n    option = {\n        name = sol_obs_gen.9.c\n        change_gold_effect = { scale = 2 }\n        add_prestige = prestige_mild_penalty\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.9.a\n    sol_obs_switch_policy_ignore_coffee = yes\n    add_government_power = government_power_extreme_penalty\n}",
          "name": {
            "key": "sol_obs_gen.9.a",
            "raw_zh": "既然管不住，干脆取消限制吧。",
            "zh": "既然管不住，干脆取消限制吧。",
            "raw_en": "If it cannot be enforced, lift the restrictions.",
            "en": "If it cannot be enforced, lift the restrictions."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_switch_policy_ignore_coffee",
              "raw": "sol_obs_switch_policy_ignore_coffee = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "咖啡[sol_obs_policy|e]免费切换为「忽视」",
                "en": "Switch coffee [sol_obs_policy|e] to Ignore for free"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "remove_country_modifier",
                  "key": "sol_obs_coffee_restrict_mod",
                  "duration": {},
                  "guards": [
                    "limit = {\n    has_country_modifier = sol_obs_coffee_restrict_mod\n}"
                  ],
                  "via": "sol_obs_clear_policy_coffee"
                },
                {
                  "action": "remove_country_modifier",
                  "key": "sol_obs_coffee_promote_mod",
                  "duration": {},
                  "guards": [
                    "limit = {\n    has_country_modifier = sol_obs_coffee_promote_mod\n}"
                  ],
                  "via": "sol_obs_clear_policy_coffee"
                }
              ],
              "scripts": [
                "sol_obs_switch_policy_ignore_coffee",
                "sol_obs_clear_policy_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_SWITCH_POLICY_IGNORE_COFFEE_GLOBAL",
                "raw_zh": "咖啡[sol_obs_policy|e]免费切换为「忽视」",
                "zh": "咖啡[sol_obs_policy|e]免费切换为「忽视」",
                "raw_en": "Switch coffee [sol_obs_policy|e] to Ignore for free",
                "en": "Switch coffee [sol_obs_policy|e] to Ignore for free"
              }
            },
            {
              "action": "add_government_power",
              "raw": "add_government_power = government_power_extreme_penalty",
              "value": "government_power_extreme_penalty",
              "amount": "-10",
              "target": "",
              "summary": {
                "zh": "政府力量 -10",
                "en": "add government power -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.9.b\n    sol_obs_change_stance_coffee = { value = -15 }\n    add_stability = stability_mild_penalty\n}",
          "name": {
            "key": "sol_obs_gen.9.b",
            "raw_zh": "严厉打击走私，绝不姑息！",
            "zh": "严厉打击走私，绝不姑息！",
            "raw_en": "Enforce the ban to the letter!",
            "en": "Enforce the ban to the letter!"
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 15",
                "en": "Decrease coffee [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "add_stability",
              "raw": "add_stability = stability_mild_penalty",
              "value": "stability_mild_penalty",
              "amount": "-7",
              "target": "",
              "summary": {
                "zh": "稳定度 -7",
                "en": "add stability -7"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.9.c\n    change_gold_effect = { scale = 2 }\n    add_prestige = prestige_mild_penalty\n}",
          "name": {
            "key": "sol_obs_gen.9.c",
            "raw_zh": "只要国库也能分到一杯羹，就先睁一只眼闭一只眼吧。",
            "zh": "只要国库也能分到一杯羹，就先睁一只眼闭一只眼吧。",
            "raw_en": "As long as the treasury gets its cut, look the other way.",
            "en": "As long as the treasury gets its cut, look the other way."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 2 }",
              "value": "2",
              "amount": "2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +2",
                "en": "Gold scale +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_prestige",
              "raw": "add_prestige = prestige_mild_penalty",
              "value": "prestige_mild_penalty",
              "amount": "-10",
              "target": "",
              "summary": {
                "zh": "威望 -10",
                "en": "add prestige -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "咖啡局势可见",
          "en": "coffee situation visible"
        },
        {
          "zh": "咖啡结局尚未确定",
          "en": "coffee outcome unsettled"
        },
        {
          "zh": "咖啡事件 9未处于已见状态",
          "en": "coffee event 9 not marked seen"
        },
        {
          "zh": "咖啡政策 = -1",
          "en": "coffee policy = -1"
        },
        {
          "zh": "咖啡热度 ≥20 占比 >= 15%",
          "en": "coffee share at heat ≥20 >= 15%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_coffee = yes",
            "en": "set variable sol_obs_ev_cd_coffee = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_seen_coffee_9 value = yes years = 15 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_coffee_9 = yes",
            "en": "set variable sol_obs_seen_coffee_9 = yes"
          },
          "context": [],
          "duration": {
            "years": "15"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_seen_coffee_9 }\n    sol_obs_display_policy_coffee = -1\n    sol_obs_display_hot20_share_coffee >= 0.15\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n    set_variable = { name = sol_obs_seen_coffee_9 value = yes years = 15 }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 300
    },
    {
      "id": "sol_obs_gen.10",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_gen.10.title",
        "raw_zh": "街头流传的歌谣",
        "zh": "街头流传的歌谣",
        "raw_en": "Popular Verses and Songs",
        "en": "Popular Verses and Songs"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.10.desc",
            "raw_zh": "一名街头歌手靠一首新歌赚了不少钱。歌里的新郎在新婚之夜困得睁不开眼，多亏了一壶咖啡，婚后的日子才过得这么美满。印刷商把歌词印在描绘新婚之夜的木刻画下方，一张张挂在市集的绳子上出售。\\n\\n神职人员最近也常常听到这首歌，尤其是在礼拜的时候。这首歌的曲调来自一首大家从小就会唱的赞美诗。会众唱到第二段，有人就把新郎的故事唱了出来。",
            "zh": "一名街头歌手靠一首新歌赚了不少钱。歌里的新郎在新婚之夜困得睁不开眼，多亏了一壶咖啡，婚后的日子才过得这么美满。印刷商把歌词印在描绘新婚之夜的木刻画下方，一张张挂在市集的绳子上出售。\\n\\n神职人员最近也常常听到这首歌，尤其是在礼拜的时候。这首歌的曲调来自一首大家从小就会唱的赞美诗。会众唱到第二段，有人就把新郎的故事唱了出来。",
            "raw_en": "A street singer has made a small fortune with a ballad about a sleepy bridegroom who owes the happiness of his marriage to a pot of coffee. Printers have set the words beneath a woodcut of the wedding night, and copies hang for sale from strings across the market.\\n\\nOur clergy have heard rather more of it than they wished. The tune belongs to a familiar hymn, and the congregation has begun to confuse the verses.",
            "en": "A street singer has made a small fortune with a ballad about a sleepy bridegroom who owes the happiness of his marriage to a pot of coffee. Printers have set the words beneath a woodcut of the wedding night, and copies hang for sale from strings across the market.\\n\\nOur clergy have heard rather more of it than they wished. The tune belongs to a familiar hymn, and the congregation has begun to confuse the verses."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_coffee",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_ev_cd_coffee }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.10 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 80,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "咖啡局势可见",
              "en": "coffee situation visible"
            },
            {
              "zh": "咖啡结局尚未确定",
              "en": "coffee outcome unsettled"
            },
            {
              "zh": "咖啡事件冷却未生效",
              "en": "coffee event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.10 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.10.title\n    desc = sol_obs_gen.10.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_coffee = yes\n        NOT = { has_variable = sol_obs_outcome_coffee }\n        NOT = { has_variable = sol_obs_seen_coffee_10 }\n        sol_obs_display_hot45_share_coffee >= 0.20\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n        set_variable = sol_obs_seen_coffee_10\n    }\n    option = {\n        name = sol_obs_gen.10.a\n        add_prestige = prestige_mild_bonus\n        add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.10.a\n    add_prestige = prestige_mild_bonus\n    add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }\n}",
          "name": {
            "key": "sol_obs_gen.10.a",
            "raw_zh": "挺有意思的，随他们唱去吧。",
            "zh": "挺有意思的，随他们唱去吧。",
            "raw_en": "Catchy enough—let them sing.",
            "en": "Catchy enough—let them sing."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_prestige",
              "raw": "add_prestige = prestige_mild_bonus",
              "value": "prestige_mild_bonus",
              "amount": "10",
              "target": "",
              "summary": {
                "zh": "威望 +10",
                "en": "add prestige +10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "clergy_estate",
              "summary": {
                "zh": "阶层满意度 · 教士 -0.1",
                "en": "add estate satisfaction · clergy estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "咖啡局势可见",
          "en": "coffee situation visible"
        },
        {
          "zh": "咖啡结局尚未确定",
          "en": "coffee outcome unsettled"
        },
        {
          "zh": "咖啡事件 10未处于已见状态",
          "en": "coffee event 10 not marked seen"
        },
        {
          "zh": "咖啡热度 ≥45 占比 >= 20%",
          "en": "coffee share at heat ≥45 >= 20%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_coffee = yes",
            "en": "set variable sol_obs_ev_cd_coffee = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_coffee_10",
          "value": "sol_obs_seen_coffee_10",
          "amount": "sol_obs_seen_coffee_10",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_coffee_10",
            "en": "set variable sol_obs_seen_coffee_10"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_seen_coffee_10 }\n    sol_obs_display_hot45_share_coffee >= 0.20\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n    set_variable = sol_obs_seen_coffee_10\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 339
    },
    {
      "id": "sol_obs_gen.11",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_gen.11.title",
        "raw_zh": "商人联合进货",
        "zh": "商人联合进货",
        "raw_en": "Merchants Pool Their Orders",
        "en": "Merchants Pool Their Orders"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.11.desc",
            "raw_zh": "前不久，[target_market.GetName]的旅店老板还去杂货店买咖啡豆，每次只买几把，一袋豆子够店主卖上大半个季度。现在，旅店常常光是招待早晨那批客人，就把一整天的存货用完了。\\n\\n旅店老板和杂货商在同一份订单上盖了印。以后每逢集市开张，运货人就把整袋的咖啡豆送到最大的旅店后院，负责过秤的人宣誓保证公平，再按各家的份额分装。",
            "zh": "前不久，[target_market.GetName]的旅店老板还去杂货店买咖啡豆，每次只买几把，一袋豆子够店主卖上大半个季度。现在，旅店常常光是招待早晨那批客人，就把一整天的存货用完了。\\n\\n旅店老板和杂货商在同一份订单上盖了印。以后每逢集市开张，运货人就把整袋的咖啡豆送到最大的旅店后院，负责过秤的人宣誓保证公平，再按各家的份额分装。",
            "raw_en": "Until lately the innkeepers of [target_market.GetName] bought their coffee by the handful from the grocers. A single sack would last a shop most of a season. Now a single morning's custom will often exhaust the day's supply.\\n\\nThe innkeepers and grocers have put their seals to a common order. Each market day a carrier is to bring the sacks to the largest inn's yard, where a sworn weigher will divide the beans among the subscribers.",
            "en": "Until lately the innkeepers of [target_market.GetName] bought their coffee by the handful from the grocers. A single sack would last a shop most of a season. Now a single morning's custom will often exhaust the day's supply.\\n\\nThe innkeepers and grocers have put their seals to a common order. Each market day a carrier is to bring the sacks to the largest inn's yard, where a sworn weigher will divide the beans among the subscribers."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_coffee",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_ev_cd_coffee }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.11 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 81,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "咖啡局势可见",
              "en": "coffee situation visible"
            },
            {
              "zh": "咖啡结局尚未确定",
              "en": "coffee outcome unsettled"
            },
            {
              "zh": "咖啡事件冷却未生效",
              "en": "coffee event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.11 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.11.title\n    desc = sol_obs_gen.11.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_coffee = yes\n        NOT = { has_variable = sol_obs_outcome_coffee }\n        NOT = { has_variable = sol_obs_seen_coffee_11 }\n        any_owned_location = { is_market_center = yes }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n        set_variable = { name = sol_obs_seen_coffee_11 value = yes years = 10 }\n        random_owned_location = {\n            limit = { is_market_center = yes exists = market }\n            market = { save_scope_as = target_market }\n        }\n    }\n    option = {\n        name = sol_obs_gen.11.a\n        if = {\n            limit = {\n                exists = scope:target_market\n            }\n            scope:target_market = {\n                add_temporary_demand = {\n                    type = demand:sol_obs_coffee_market_surge\n                    years = 10\n                }\n            }\n        }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.11.a\n    if = {\n        limit = {\n            exists = scope:target_market\n        }\n        scope:target_market = {\n            add_temporary_demand = {\n                type = demand:sol_obs_coffee_market_surge\n                years = 10\n            }\n        }\n    }\n}",
          "name": {
            "key": "sol_obs_gen.11.a",
            "raw_zh": "好吧，这会推高当地的需求。",
            "zh": "好吧，这会推高当地的需求。",
            "raw_en": "Very well—that will keep demand high.",
            "en": "Very well—that will keep demand high."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_temporary_demand",
              "raw": "add_temporary_demand = {\n    type = demand:sol_obs_coffee_market_surge\n    years = 10\n}",
              "value": "",
              "amount": "",
              "target": "sol_obs_coffee_market_surge",
              "summary": {
                "zh": "临时市场需求",
                "en": "add temporary demand"
              },
              "context": [
                {
                  "zh": "若 (存在 = scope:target_market)",
                  "en": "if (exists = scope:target market)"
                },
                {
                  "zh": "scope:target_market",
                  "en": "scope:target market"
                }
              ],
              "duration": {
                "years": "10"
              },
              "refs": [
                {
                  "action": "add_temporary_demand",
                  "key": "sol_obs_coffee_market_surge",
                  "duration": {
                    "years": "10"
                  },
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "咖啡局势可见",
          "en": "coffee situation visible"
        },
        {
          "zh": "咖啡结局尚未确定",
          "en": "coffee outcome unsettled"
        },
        {
          "zh": "咖啡事件 11未处于已见状态",
          "en": "coffee event 11 not marked seen"
        },
        {
          "zh": "存在自有地点 (市场中心)",
          "en": "any owned location (is market center)"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_coffee = yes",
            "en": "set variable sol_obs_ev_cd_coffee = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_seen_coffee_11 value = yes years = 10 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_coffee_11 = yes",
            "en": "set variable sol_obs_seen_coffee_11 = yes"
          },
          "context": [],
          "duration": {
            "years": "10"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "save_scope_as",
          "raw": "save_scope_as = target_market",
          "value": "target_market",
          "amount": "target_market",
          "target": "",
          "summary": {
            "zh": "保存目标 target_market",
            "en": "save scope as target_market"
          },
          "context": [
            {
              "zh": "随机自有地点 (市场中心 且 存在 = 市场)",
              "en": "random owned location (is market center and exists = market)"
            },
            {
              "zh": "市场",
              "en": "market"
            }
          ],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_coffee = yes\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    NOT = { has_variable = sol_obs_seen_coffee_11 }\n    any_owned_location = { is_market_center = yes }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_coffee value = yes months = 18 }\n    set_variable = { name = sol_obs_seen_coffee_11 value = yes years = 10 }\n    random_owned_location = {\n        limit = { is_market_center = yes exists = market }\n        market = { save_scope_as = target_market }\n    }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 367
    },
    {
      "id": "sol_obs_gen.101",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_gen.101.title",
        "raw_zh": "港口的新货物",
        "zh": "港口的新货物",
        "raw_en": "New Cargo at the Wharves",
        "en": "New Cargo at the Wharves"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.101.desc",
            "raw_zh": "商船在海上颠簸了好几个星期，刚靠岸，买家就急着下去看货，结果被舱底的臭气熏得顺着梯子退了回来。一位商人割开茶箱外的草席，指给大家看里面那层薄薄的金属衬里。箱里的茶叶一点也没受潮。\\n\\n有人从船上的厨房借来一把水壶。海关的办事员登船时，从首都来的几位店主正传递着一碗茶，轮流品尝，还把泡开的叶子摊在碗盖上，仔细比较大小和颜色。",
            "zh": "商船在海上颠簸了好几个星期，刚靠岸，买家就急着下去看货，结果被舱底的臭气熏得顺着梯子退了回来。一位商人割开茶箱外的草席，指给大家看里面那层薄薄的金属衬里。箱里的茶叶一点也没受潮。\\n\\n有人从船上的厨房借来一把水壶。海关的办事员登船时，从首都来的几位店主正传递着一碗茶，轮流品尝，还把泡开的叶子摊在碗盖上，仔细比较大小和颜色。",
            "raw_en": "After a long and stormy passage, the stench of the bilge sent the buyers back up the ladder. A merchant cut through the matting of a chest and showed them the thin metal lining that had kept his tea dry.\\n\\nA kettle was borrowed from the galley. By the time the customs clerk came aboard, the shopkeepers of the capital were passing a bowl from hand to hand and comparing the leaves spread upon the lid.",
            "en": "After a long and stormy passage, the stench of the bilge sent the buyers back up the ladder. A merchant cut through the matting of a chest and showed them the thin metal lining that had kept his tea dry.\\n\\nA kettle was borrowed from the galley. By the time the customs clerk came aboard, the shopkeepers of the capital were passing a bowl from hand to hand and comparing the leaves spread upon the lid."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tea",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_ev_cd_tea }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.101 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 269,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "茶局势可见",
              "en": "tea situation visible"
            },
            {
              "zh": "茶结局尚未确定",
              "en": "tea outcome unsettled"
            },
            {
              "zh": "茶事件冷却未生效",
              "en": "tea event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.101 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.101.title\n    desc = sol_obs_gen.101.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tea = yes\n        NOT = { has_variable = sol_obs_outcome_tea }\n        NOT = { has_variable = sol_obs_seen_tea_1 }\n        has_ports = yes\n        sol_obs_display_hot20_share_tea < 0.45\n        capital ?= { is_land = yes has_owner = yes }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n        set_variable = sol_obs_seen_tea_1\n    }\n    option = {\n        name = sol_obs_gen.101.a\n        sol_obs_pulse_capital_tea = { value = 12 }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.101.a\n    sol_obs_pulse_capital_tea = { value = 12 }\n}",
          "name": {
            "key": "sol_obs_gen.101.a",
            "raw_zh": "那就看看大家喜不喜欢吧。",
            "zh": "那就看看大家喜不喜欢吧。",
            "raw_en": "Let us see what the city makes of it.",
            "en": "Let us see what the city makes of it."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_pulse_capital_tea",
              "raw": "sol_obs_pulse_capital_tea = { value = 12 }",
              "value": "12",
              "amount": "12",
              "target": "",
              "summary": {
                "zh": "首都茶叶[sol_obs_heat|e]提高 12",
                "en": "Increase tea [sol_obs_heat|e] in the capital by 12"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_pulse_capital_tea",
                "sol_obs_pulse_tea",
                "sol_obs_commit_heat_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_PULSE_CAPITAL_TEA_GLOBAL",
                "raw_zh": "首都茶叶[sol_obs_heat|e]提高 $VALUE|0Y$",
                "zh": "首都茶叶[sol_obs_heat|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tea [sol_obs_heat|e] in the capital by $VALUE|0Y$",
                "en": "Increase tea [sol_obs_heat|e] in the capital by $VALUE|0Y$"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "茶局势可见",
          "en": "tea situation visible"
        },
        {
          "zh": "茶结局尚未确定",
          "en": "tea outcome unsettled"
        },
        {
          "zh": "茶事件 1未处于已见状态",
          "en": "tea event 1 not marked seen"
        },
        {
          "zh": "拥有港口",
          "en": "has ports"
        },
        {
          "zh": "茶热度 ≥20 占比 < 45%",
          "en": "tea share at heat ≥20 < 45%"
        },
        {
          "zh": "首都 (陆地 · 有所有者)",
          "en": "capital (is land · has owner)"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tea = yes",
            "en": "set variable sol_obs_ev_cd_tea = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tea_1",
          "value": "sol_obs_seen_tea_1",
          "amount": "sol_obs_seen_tea_1",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tea_1",
            "en": "set variable sol_obs_seen_tea_1"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_seen_tea_1 }\n    has_ports = yes\n    sol_obs_display_hot20_share_tea < 0.45\n    capital ?= { is_land = yes has_owner = yes }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n    set_variable = sol_obs_seen_tea_1\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 408
    },
    {
      "id": "sol_obs_gen.102",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_gen.102.title",
        "raw_zh": "宫廷的新时尚",
        "zh": "宫廷的新时尚",
        "raw_en": "A Novelty at Court",
        "en": "A Novelty at Court"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.102.desc",
            "raw_zh": "前些日子送到宫廷的那套瓷碗终于派上了用场。每天下午，几位年轻的宫廷女官都会搬来椅子，围坐在大厅一角的窗边，轮流给大家泡茶。\\n\\n昨天，一位年长的贵妇恰好在她们喝茶时走了进来。按照宫廷礼节，她的座次排在屋里所有人之前。大家一时有些尴尬。坐在主位上的是她们当中年纪最小的姑娘，手里还提着一壶滚烫的水。",
            "zh": "前些日子送到宫廷的那套瓷碗终于派上了用场。每天下午，几位年轻的宫廷女官都会搬来椅子，围坐在大厅一角的窗边，轮流给大家泡茶。\\n\\n昨天，一位年长的贵妇恰好在她们喝茶时走了进来。按照宫廷礼节，她的座次排在屋里所有人之前。大家一时有些尴尬。坐在主位上的是她们当中年纪最小的姑娘，手里还提着一壶滚烫的水。",
            "raw_en": "The porcelain bowls presented to our court have at last found a use. The younger ladies of the household gather each afternoon in a deep window recess, taking turns to prepare the tea.\\n\\nYesterday an elderly noblewoman arrived in the midst of this little ceremony. By long custom she takes precedence over every lady present. There was some embarrassment when she found the youngest of them seated at the head of the table, kettle in hand.",
            "en": "The porcelain bowls presented to our court have at last found a use. The younger ladies of the household gather each afternoon in a deep window recess, taking turns to prepare the tea.\\n\\nYesterday an elderly noblewoman arrived in the midst of this little ceremony. By long custom she takes precedence over every lady present. There was some embarrassment when she found the youngest of them seated at the head of the table, kettle in hand."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tea",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_ev_cd_tea }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.102 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 270,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "茶局势可见",
              "en": "tea situation visible"
            },
            {
              "zh": "茶结局尚未确定",
              "en": "tea outcome unsettled"
            },
            {
              "zh": "茶事件冷却未生效",
              "en": "tea event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.102 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.102.title\n    desc = sol_obs_gen.102.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tea = yes\n        NOT = { has_variable = sol_obs_outcome_tea }\n        NOT = { has_variable = sol_obs_seen_tea_2 }\n        sol_obs_display_hot20_share_tea < 0.45\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:nobles_estate background = estate_type:nobles_estate }\n        set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n        set_variable = sol_obs_seen_tea_2\n    }\n    option = {\n        name = sol_obs_gen.102.a\n        sol_obs_change_stance_tea = { value = 15 }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }\n    }\n    option = {\n        name = sol_obs_gen.102.b\n        add_government_power = government_power_extreme_bonus\n        add_estate_satisfaction = { type = estate_type:nobles_estate value = estate_satisfaction_mild_penalty }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.102.a\n    sol_obs_change_stance_tea = { value = 15 }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }\n}",
          "name": {
            "key": "sol_obs_gen.102.a",
            "raw_zh": "在宫廷中引入这种新风尚。",
            "zh": "在宫廷中引入这种新风尚。",
            "raw_en": "Introduce it at court.",
            "en": "Introduce it at court."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 15",
                "en": "Increase tea [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 +5",
                "en": "change societal value · traditionalist vs innovative +5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.102.b\n    add_government_power = government_power_extreme_bonus\n    add_estate_satisfaction = { type = estate_type:nobles_estate value = estate_satisfaction_mild_penalty }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }\n}",
          "name": {
            "key": "sol_obs_gen.102.b",
            "raw_zh": "宫廷有宫廷的规矩，别搞这些花样。",
            "zh": "宫廷有宫廷的规矩，别搞这些花样。",
            "raw_en": "The court has its own traditions.",
            "en": "The court has its own traditions."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_government_power",
              "raw": "add_government_power = government_power_extreme_bonus",
              "value": "government_power_extreme_bonus",
              "amount": "10",
              "target": "",
              "summary": {
                "zh": "政府力量 +10",
                "en": "add government power +10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:nobles_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "nobles_estate",
              "summary": {
                "zh": "阶层满意度 · 贵族 -0.1",
                "en": "add estate satisfaction · nobles estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 -5",
                "en": "change societal value · traditionalist vs innovative -5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "茶局势可见",
          "en": "tea situation visible"
        },
        {
          "zh": "茶结局尚未确定",
          "en": "tea outcome unsettled"
        },
        {
          "zh": "茶事件 2未处于已见状态",
          "en": "tea event 2 not marked seen"
        },
        {
          "zh": "茶热度 ≥20 占比 < 45%",
          "en": "tea share at heat ≥20 < 45%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:nobles_estate background = estate_type:nobles_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 贵族",
            "en": "event illustration estate effect · nobles estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tea = yes",
            "en": "set variable sol_obs_ev_cd_tea = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tea_2",
          "value": "sol_obs_seen_tea_2",
          "amount": "sol_obs_seen_tea_2",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tea_2",
            "en": "set variable sol_obs_seen_tea_2"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_seen_tea_2 }\n    sol_obs_display_hot20_share_tea < 0.45\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:nobles_estate background = estate_type:nobles_estate }\n    set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n    set_variable = sol_obs_seen_tea_2\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 437
    },
    {
      "id": "sol_obs_gen.103",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_gen.103.title",
        "raw_zh": "医生的争论",
        "zh": "医生的争论",
        "raw_en": "The Physicians' Debate",
        "en": "The Physicians' Debate"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.103.desc",
            "raw_zh": "一位医生把昨晚吃剩的菜端到众人面前，盘子边上凝着一圈油脂。他往盘里倒了点热茶，轻轻一晃，油脂就顺着盘沿滑了下来。接着，他向大家解释了饭后喝茶对肠胃的好处。\\n\\n掌声还没停，另一位医生就请人再拿一个沾满油脂的盘子来。他也准备了一把壶，壶里只装了热水。关于接下来发生的事，城里已经传出了好几种说法，谁也说服不了谁。",
            "zh": "一位医生把昨晚吃剩的菜端到众人面前，盘子边上凝着一圈油脂。他往盘里倒了点热茶，轻轻一晃，油脂就顺着盘沿滑了下来。接着，他向大家解释了饭后喝茶对肠胃的好处。\\n\\n掌声还没停，另一位医生就请人再拿一个沾满油脂的盘子来。他也准备了一把壶，壶里只装了热水。关于接下来发生的事，城里已经传出了好几种说法，谁也说服不了谁。",
            "raw_en": "Tea has found its way into the learned disputes of our physicians. One doctor publicly exhibited the greasy remains of a supper and showed how readily a little hot tea carried the fat from the sides of the dish.\\n\\nHis account of the benefits to the stomach met with great applause until a colleague sent for a second dish and a jug of plain hot water. Several irreconcilable accounts of the experiment are now in circulation.",
            "en": "Tea has found its way into the learned disputes of our physicians. One doctor publicly exhibited the greasy remains of a supper and showed how readily a little hot tea carried the fat from the sides of the dish.\\n\\nHis account of the benefits to the stomach met with great applause until a colleague sent for a second dish and a jug of plain hot water. Several irreconcilable accounts of the experiment are now in circulation."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tea",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_ev_cd_tea }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.103 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 271,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "茶局势可见",
              "en": "tea situation visible"
            },
            {
              "zh": "茶结局尚未确定",
              "en": "tea outcome unsettled"
            },
            {
              "zh": "茶事件冷却未生效",
              "en": "tea event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.103 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.103.title\n    desc = sol_obs_gen.103.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tea = yes\n        NOT = { has_variable = sol_obs_outcome_tea }\n        NOT = { has_variable = sol_obs_seen_tea_3 }\n        sol_obs_display_hot20_share_tea < 0.50\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }\n        set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n        set_variable = sol_obs_seen_tea_3\n    }\n    option = {\n        name = sol_obs_gen.103.a\n        sol_obs_change_stance_tea = { value = 15 }\n    }\n    option = {\n        name = sol_obs_gen.103.b\n        sol_obs_change_stance_tea = { value = -15 }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.103.a\n    sol_obs_change_stance_tea = { value = 15 }\n}",
          "name": {
            "key": "sol_obs_gen.103.a",
            "raw_zh": "听起来不错，反正总比整天喝酒强。",
            "zh": "听起来不错，反正总比整天喝酒强。",
            "raw_en": "Sounds promising—surely better than drinking all day.",
            "en": "Sounds promising—surely better than drinking all day."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 15",
                "en": "Increase tea [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.103.b\n    sol_obs_change_stance_tea = { value = -15 }\n}",
          "name": {
            "key": "sol_obs_gen.103.b",
            "raw_zh": "为了健康着想，还是听从警告吧。",
            "zh": "为了健康着想，还是听从警告吧。",
            "raw_en": "Better heed the warnings for everyone's health.",
            "en": "Better heed the warnings for everyone's health."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 15",
                "en": "Decrease tea [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "茶局势可见",
          "en": "tea situation visible"
        },
        {
          "zh": "茶结局尚未确定",
          "en": "tea outcome unsettled"
        },
        {
          "zh": "茶事件 3未处于已见状态",
          "en": "tea event 3 not marked seen"
        },
        {
          "zh": "茶热度 ≥20 占比 < 50%",
          "en": "tea share at heat ≥20 < 50%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 教士",
            "en": "event illustration estate effect · clergy estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tea = yes",
            "en": "set variable sol_obs_ev_cd_tea = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tea_3",
          "value": "sol_obs_seen_tea_3",
          "amount": "sol_obs_seen_tea_3",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tea_3",
            "en": "set variable sol_obs_seen_tea_3"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_seen_tea_3 }\n    sol_obs_display_hot20_share_tea < 0.50\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }\n    set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n    set_variable = sol_obs_seen_tea_3\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 471
    },
    {
      "id": "sol_obs_gen.104",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_gen.104.title",
        "raw_zh": "资金外流",
        "zh": "资金外流",
        "raw_en": "Outflow of Coin",
        "en": "Outflow of Coin"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.104.desc",
            "raw_zh": "常来我国卖茶的那位商人，也是本地高级毛料的大买家。过去，几包呢绒就能抵清一整批茶叶的货款。自从城里流行起喝茶，我们向他买的茶叶越来越多，卖给他的布料却没增加多少。\\n\\n国内没有地方出产茶叶。上次集市散场时，茶商照常装走了一车布料，剩下的货款用白银结清，装了满满一箱。搬运工刚把箱子抬上车，车轴就被压断了。",
            "zh": "常来我国卖茶的那位商人，也是本地高级毛料的大买家。过去，几包呢绒就能抵清一整批茶叶的货款。自从城里流行起喝茶，我们向他买的茶叶越来越多，卖给他的布料却没增加多少。\\n\\n国内没有地方出产茶叶。上次集市散场时，茶商照常装走了一车布料，剩下的货款用白银结清，装了满满一箱。搬运工刚把箱子抬上车，车轴就被压断了。",
            "raw_en": "Our tea merchant is among the best customers for our fine cloth. For many years a few bales of woollens sufficed to settle his account. Since tea came into favour in our towns, the balance has turned very much to his advantage.\\n\\nOur soil yields none of the leaf. At the last fair he took away his customary load of cloth, together with a strongbox of silver so heavy that it broke the axle of his cart.",
            "en": "Our tea merchant is among the best customers for our fine cloth. For many years a few bales of woollens sufficed to settle his account. Since tea came into favour in our towns, the balance has turned very much to his advantage.\\n\\nOur soil yields none of the leaf. At the last fair he took away his customary load of cloth, together with a strongbox of silver so heavy that it broke the axle of his cart."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tea",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_ev_cd_tea }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.104 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 272,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "茶局势可见",
              "en": "tea situation visible"
            },
            {
              "zh": "茶结局尚未确定",
              "en": "tea outcome unsettled"
            },
            {
              "zh": "茶事件冷却未生效",
              "en": "tea event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.104 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.104.title\n    desc = sol_obs_gen.104.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tea = yes\n        NOT = { has_variable = sol_obs_outcome_tea }\n        NOT = { has_variable = sol_obs_seen_tea_4 }\n        sol_obs_display_hot20_share_tea >= 0.25\n        NOT = { any_owned_location = { raw_material ?= goods:tea } }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n        set_variable = sol_obs_seen_tea_4\n    }\n    option = {\n        name = sol_obs_gen.104.a\n        change_gold_effect = { scale = 2 }\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n        if = {\n            limit = {\n                current_age_or_later = { age = age_4_reformation }\n            }\n            change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_left }\n        }\n        else = {\n            change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_right }\n        }\n    }\n    option = {\n        name = sol_obs_gen.104.b\n        sol_obs_change_stance_tea = { value = -15 }\n    }\n    option = {\n        name = sol_obs_gen.104.c\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n        change_gold_effect = { scale = -2 }\n        if = {\n            limit = {\n                current_age_or_later = { age = age_4_reformation }\n            }\n            change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_right }\n        }\n        else = {\n            change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_left }\n        }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.104.a\n    change_gold_effect = { scale = 2 }\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n    if = {\n        limit = {\n            current_age_or_later = { age = age_4_reformation }\n        }\n        change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_left }\n    }\n    else = {\n        change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_right }\n    }\n}",
          "name": {
            "key": "sol_obs_gen.104.a",
            "raw_zh": "对这种进口商品加征关税。",
            "zh": "对这种进口商品加征关税。",
            "raw_en": "Tax the imports.",
            "en": "Tax the imports."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 2 }",
              "value": "2",
              "amount": "2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +2",
                "en": "Gold scale +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.1",
                "en": "add estate satisfaction · burghers estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "mercantilism_vs_free_trade",
              "summary": {
                "zh": "社会价值观 · 重商 ↔ 自由贸易 -5",
                "en": "change societal value · mercantilism vs free trade -5"
              },
              "context": [
                {
                  "zh": "若 (所处时代不早于 宗教改革时代)",
                  "en": "if (current age or later age 4 reformation)"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "capital_economy_vs_traditional_economy",
              "summary": {
                "zh": "社会价值观 · 资本经济 ↔ 传统经济 +5",
                "en": "change societal value · capital economy vs traditional economy +5"
              },
              "context": [
                {
                  "zh": "否则",
                  "en": "else"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.104.b\n    sol_obs_change_stance_tea = { value = -15 }\n}",
          "name": {
            "key": "sol_obs_gen.104.b",
            "raw_zh": "鼓励民众减少在这方面的开销。",
            "zh": "鼓励民众减少在这方面的开销。",
            "raw_en": "Encourage people to spend less on it.",
            "en": "Encourage people to spend less on it."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 15",
                "en": "Decrease tea [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.104.c\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n    change_gold_effect = { scale = -2 }\n    if = {\n        limit = {\n            current_age_or_later = { age = age_4_reformation }\n        }\n        change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_right }\n    }\n    else = {\n        change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_left }\n    }\n}",
          "name": {
            "key": "sol_obs_gen.104.c",
            "raw_zh": "别去干扰自由贸易。",
            "zh": "别去干扰自由贸易。",
            "raw_en": "Leave trade alone.",
            "en": "Leave trade alone."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }",
              "value": "estate_satisfaction_mild_bonus",
              "amount": "0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 +0.1",
                "en": "add estate satisfaction · burghers estate +0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = -2 }",
              "value": "-2",
              "amount": "-2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 -2",
                "en": "Gold scale -2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "mercantilism_vs_free_trade",
              "summary": {
                "zh": "社会价值观 · 重商 ↔ 自由贸易 +5",
                "en": "change societal value · mercantilism vs free trade +5"
              },
              "context": [
                {
                  "zh": "若 (所处时代不早于 宗教改革时代)",
                  "en": "if (current age or later age 4 reformation)"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "capital_economy_vs_traditional_economy",
              "summary": {
                "zh": "社会价值观 · 资本经济 ↔ 传统经济 -5",
                "en": "change societal value · capital economy vs traditional economy -5"
              },
              "context": [
                {
                  "zh": "否则",
                  "en": "else"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "茶局势可见",
          "en": "tea situation visible"
        },
        {
          "zh": "茶结局尚未确定",
          "en": "tea outcome unsettled"
        },
        {
          "zh": "茶事件 4未处于已见状态",
          "en": "tea event 4 not marked seen"
        },
        {
          "zh": "茶热度 ≥20 占比 >= 25%",
          "en": "tea share at heat ≥20 >= 25%"
        },
        {
          "zh": "非(存在自有地点 (原料 ?= 茶))",
          "en": "not (any owned location (raw material ?= goods:tea))"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tea = yes",
            "en": "set variable sol_obs_ev_cd_tea = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tea_4",
          "value": "sol_obs_seen_tea_4",
          "amount": "sol_obs_seen_tea_4",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tea_4",
            "en": "set variable sol_obs_seen_tea_4"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_seen_tea_4 }\n    sol_obs_display_hot20_share_tea >= 0.25\n    NOT = { any_owned_location = { raw_material ?= goods:tea } }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n    set_variable = sol_obs_seen_tea_4\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 502
    },
    {
      "id": "sol_obs_gen.105",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_gen.105.title",
        "raw_zh": "市场短缺",
        "zh": "市场短缺",
        "raw_en": "Shortage in the Market",
        "en": "Shortage in the Market"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.105.desc",
            "raw_zh": "在茶商聚集的那条街上，顾客以前可以把店里每种茶都尝一遍再决定买哪种。现在存货少得可怜，店员只肯从架子上取下玻璃瓶，隔着玻璃给人看一眼干茶叶，连瓶塞都舍不得拔。\\n\\n昨天，一位靠替人洗衣服为生的妇女照常带了几枚铜币来。才隔了几天，柜台上的茶她已经一样都买不起了。最后，店员把秤盘上剩的茶末扫到纸上，给她包了一小包。",
            "zh": "在茶商聚集的那条街上，顾客以前可以把店里每种茶都尝一遍再决定买哪种。现在存货少得可怜，店员只肯从架子上取下玻璃瓶，隔着玻璃给人看一眼干茶叶，连瓶塞都舍不得拔。\\n\\n昨天，一位靠替人洗衣服为生的妇女照常带了几枚铜币来。才隔了几天，柜台上的茶她已经一样都买不起了。最后，店员把秤盘上剩的茶末扫到纸上，给她包了一小包。",
            "raw_en": "In the tea merchants' lane the custom was to brew a pinch of each variety for prospective buyers. So little tea remains here that the shop boys now show the dry leaf through the glass of a stoppered bottle.\\n\\nYesterday a woman who takes in washing brought her usual copper coins to the counter. Since her last visit the price had risen beyond her means. She left with a paper of sweepings from the scales.",
            "en": "In the tea merchants' lane the custom was to brew a pinch of each variety for prospective buyers. So little tea remains here that the shop boys now show the dry leaf through the glass of a stoppered bottle.\\n\\nYesterday a woman who takes in washing brought her usual copper coins to the counter. Since her last visit the price had risen beyond her means. She left with a paper of sweepings from the scales."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tea",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_ev_cd_tea }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.105 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 273,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "茶局势可见",
              "en": "tea situation visible"
            },
            {
              "zh": "茶结局尚未确定",
              "en": "tea outcome unsettled"
            },
            {
              "zh": "茶事件冷却未生效",
              "en": "tea event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.105 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.105.title\n    desc = sol_obs_gen.105.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tea = yes\n        NOT = { has_variable = sol_obs_outcome_tea }\n        NOT = { has_variable = sol_obs_seen_tea_5 }\n        sol_obs_display_market_demand_tea > 0\n        sol_obs_display_market_fulfillment_tea < 0.45\n        sol_obs_display_hot20_share_tea >= 0.15\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:peasants_estate background = estate_type:peasants_estate }\n        set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n        set_variable = { name = sol_obs_seen_tea_5 value = yes years = 15 }\n    }\n    option = {\n        name = sol_obs_gen.105.a\n        change_gold_effect = { scale = -2 }\n    }\n    option = {\n        name = sol_obs_gen.105.b\n        sol_obs_change_stance_tea = { value = -15 }\n        add_estate_satisfaction = { type = estate_type:peasants_estate value = estate_satisfaction_mild_penalty }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.105.a\n    change_gold_effect = { scale = -2 }\n}",
          "name": {
            "key": "sol_obs_gen.105.a",
            "raw_zh": "由国库出资采购，稳住市场供应。",
            "zh": "由国库出资采购，稳住市场供应。",
            "raw_en": "Fund emergency purchases to steady the market.",
            "en": "Fund emergency purchases to steady the market."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = -2 }",
              "value": "-2",
              "amount": "-2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 -2",
                "en": "Gold scale -2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.105.b\n    sol_obs_change_stance_tea = { value = -15 }\n    add_estate_satisfaction = { type = estate_type:peasants_estate value = estate_satisfaction_mild_penalty }\n}",
          "name": {
            "key": "sol_obs_gen.105.b",
            "raw_zh": "既然买不到，正好趁机戒了吧。",
            "zh": "既然买不到，正好趁机戒了吧。",
            "raw_en": "If it is out of stock, perhaps they can do without.",
            "en": "If it is out of stock, perhaps they can do without."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 15",
                "en": "Decrease tea [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:peasants_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "peasants_estate",
              "summary": {
                "zh": "阶层满意度 · 农民 -0.1",
                "en": "add estate satisfaction · peasants estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "茶局势可见",
          "en": "tea situation visible"
        },
        {
          "zh": "茶结局尚未确定",
          "en": "tea outcome unsettled"
        },
        {
          "zh": "茶事件 5未处于已见状态",
          "en": "tea event 5 not marked seen"
        },
        {
          "zh": "茶市场需求 > 0",
          "en": "tea market demand > 0"
        },
        {
          "zh": "茶市场满足率 < 45%",
          "en": "tea market fulfillment < 45%"
        },
        {
          "zh": "茶热度 ≥20 占比 >= 15%",
          "en": "tea share at heat ≥20 >= 15%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:peasants_estate background = estate_type:peasants_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 农民",
            "en": "event illustration estate effect · peasants estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tea = yes",
            "en": "set variable sol_obs_ev_cd_tea = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_seen_tea_5 value = yes years = 15 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tea_5 = yes",
            "en": "set variable sol_obs_seen_tea_5 = yes"
          },
          "context": [],
          "duration": {
            "years": "15"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_seen_tea_5 }\n    sol_obs_display_market_demand_tea > 0\n    sol_obs_display_market_fulfillment_tea < 0.45\n    sol_obs_display_hot20_share_tea >= 0.15\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:peasants_estate background = estate_type:peasants_estate }\n    set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n    set_variable = { name = sol_obs_seen_tea_5 value = yes years = 15 }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 558
    },
    {
      "id": "sol_obs_gen.106",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_gen.106.title",
        "raw_zh": "产区的抢购潮",
        "zh": "产区的抢购潮",
        "raw_en": "Boom in the Producing Regions",
        "en": "Boom in the Producing Regions"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.106.desc",
            "raw_zh": "春天采第一批茶的时候，背着茶篓的女工挤满了下山的小路。往年，她们要一路把鲜叶送进山下的制茶棚。今年，外国买家在半山腰就拦住了她们，把最嫩的茶芽全买走了。\\n\\n听说一篓茶能卖那么多银币，附近的种植户全家都上山采茶去了。城里的茶商也像每年这个时候一样，敞开库房大门准备收货。空荡荡的库房里，还能闻到去年那批茶留下的香气。",
            "zh": "春天采第一批茶的时候，背着茶篓的女工挤满了下山的小路。往年，她们要一路把鲜叶送进山下的制茶棚。今年，外国买家在半山腰就拦住了她们，把最嫩的茶芽全买走了。\\n\\n听说一篓茶能卖那么多银币，附近的种植户全家都上山采茶去了。城里的茶商也像每年这个时候一样，敞开库房大门准备收货。空荡荡的库房里，还能闻到去年那批茶留下的香气。",
            "raw_en": "At the first spring picking, women crowd the narrow paths down from our tea gardens, carrying baskets to the curing sheds. This year foreign buyers met them halfway and bought the tenderest shoots on the hillside.\\n\\nThe silver paid for a single basket has set whole families to work among the bushes. In town the dealers have opened their warehouses for the season. The scent of last year's tea still lingers in the empty rooms.",
            "en": "At the first spring picking, women crowd the narrow paths down from our tea gardens, carrying baskets to the curing sheds. This year foreign buyers met them halfway and bought the tenderest shoots on the hillside.\\n\\nThe silver paid for a single basket has set whole families to work among the bushes. In town the dealers have opened their warehouses for the season. The scent of last year's tea still lingers in the empty rooms."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tea",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_ev_cd_tea }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.106 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 274,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "茶局势可见",
              "en": "tea situation visible"
            },
            {
              "zh": "茶结局尚未确定",
              "en": "tea outcome unsettled"
            },
            {
              "zh": "茶事件冷却未生效",
              "en": "tea event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.106 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.106.title\n    desc = sol_obs_gen.106.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tea = yes\n        NOT = { has_variable = sol_obs_outcome_tea }\n        NOT = { has_variable = sol_obs_seen_tea_6 }\n        any_owned_location = { raw_material ?= goods:tea }\n        has_global_variable = sol_obs_world_hot_countries_tea\n        global_var:sol_obs_world_hot_countries_tea >= 3\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n        set_variable = sol_obs_seen_tea_6\n    }\n    option = {\n        name = sol_obs_gen.106.a\n        change_gold_effect = { scale = 2 }\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n    }\n    option = {\n        name = sol_obs_gen.106.b\n        sol_obs_change_stance_tea = { value = 15 }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.106.a\n    change_gold_effect = { scale = 2 }\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n}",
          "name": {
            "key": "sol_obs_gen.106.a",
            "raw_zh": "趁机多收一笔税款。",
            "zh": "趁机多收一笔税款。",
            "raw_en": "Take our share in taxes.",
            "en": "Take our share in taxes."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 2 }",
              "value": "2",
              "amount": "2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +2",
                "en": "Gold scale +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.1",
                "en": "add estate satisfaction · burghers estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.106.b\n    sol_obs_change_stance_tea = { value = 15 }\n}",
          "name": {
            "key": "sol_obs_gen.106.b",
            "raw_zh": "引导更多货源转向国内销售。",
            "zh": "引导更多货源转向国内销售。",
            "raw_en": "Keep more of the supply for the home market.",
            "en": "Keep more of the supply for the home market."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 15",
                "en": "Increase tea [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "茶局势可见",
          "en": "tea situation visible"
        },
        {
          "zh": "茶结局尚未确定",
          "en": "tea outcome unsettled"
        },
        {
          "zh": "茶事件 6未处于已见状态",
          "en": "tea event 6 not marked seen"
        },
        {
          "zh": "存在自有地点 (原料 ?= 茶)",
          "en": "any owned location (raw material ?= goods:tea)"
        },
        {
          "zh": "存在 茶全球热潮国家数",
          "en": "Present · tea hot countries"
        },
        {
          "zh": "茶全球热潮国家数 >= 3",
          "en": "tea hot countries >= 3"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tea = yes",
            "en": "set variable sol_obs_ev_cd_tea = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tea_6",
          "value": "sol_obs_seen_tea_6",
          "amount": "sol_obs_seen_tea_6",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tea_6",
            "en": "set variable sol_obs_seen_tea_6"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_seen_tea_6 }\n    any_owned_location = { raw_material ?= goods:tea }\n    has_global_variable = sol_obs_world_hot_countries_tea\n    global_var:sol_obs_world_hot_countries_tea >= 3\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n    set_variable = sol_obs_seen_tea_6\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 592
    },
    {
      "id": "sol_obs_gen.107",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_gen.107.title",
        "raw_zh": "兴起的茶馆",
        "zh": "兴起的茶馆",
        "raw_en": "Rise of the Teahouses",
        "en": "Rise of the Teahouses"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.107.desc",
            "raw_zh": "市集周围新开的几家茶馆都备有纸笔，客人花不了多少钱就能坐下来喝上一壶茶。进城卖菜的农民很快发现，只要再花一壶茶的钱，就能请人替自己写一封信。\\n\\n现在已经有好几位抄写员靠茶馆里的生意养活自己。每到集市开张的日子，茶馆窗外就挤满了人。写给地方法官的请愿书送出去之前，抄写员要把全村人的诉求大声读一遍，让大家听听有没有遗漏。",
            "zh": "市集周围新开的几家茶馆都备有纸笔，客人花不了多少钱就能坐下来喝上一壶茶。进城卖菜的农民很快发现，只要再花一壶茶的钱，就能请人替自己写一封信。\\n\\n现在已经有好几位抄写员靠茶馆里的生意养活自己。每到集市开张的日子，茶馆窗外就挤满了人。写给地方法官的请愿书送出去之前，抄写员要把全村人的诉求大声读一遍，让大家听听有没有遗漏。",
            "raw_en": "The new teahouses about the market furnish their guests with writing brushes, paper and a pot of tea for a modest sum. Farmers bringing produce to town discovered they could have a letter written for the price of a second pot.\\n\\nSeveral clerks now make a living at these tables. On market days crowds gather outside the windows to hear them read back the grievances of entire villages before the petitions go up to the magistrate.",
            "en": "The new teahouses about the market furnish their guests with writing brushes, paper and a pot of tea for a modest sum. Farmers bringing produce to town discovered they could have a letter written for the price of a second pot.\\n\\nSeveral clerks now make a living at these tables. On market days crowds gather outside the windows to hear them read back the grievances of entire villages before the petitions go up to the magistrate."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tea",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_ev_cd_tea }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.107 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 275,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "茶局势可见",
              "en": "tea situation visible"
            },
            {
              "zh": "茶结局尚未确定",
              "en": "tea outcome unsettled"
            },
            {
              "zh": "茶事件冷却未生效",
              "en": "tea event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.107 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.107.title\n    desc = sol_obs_gen.107.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tea = yes\n        NOT = { has_variable = sol_obs_outcome_tea }\n        NOT = { has_variable = sol_obs_seen_tea_7 }\n        sol_obs_display_hot20_share_tea >= 0.20\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n        set_variable = sol_obs_seen_tea_7\n    }\n    option = {\n        name = sol_obs_gen.107.a\n        sol_obs_change_stance_tea = { value = 15 }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }\n    }\n    option = {\n        name = sol_obs_gen.107.b\n        change_gold_effect = { scale = 2 }\n        add_government_power = government_power_extreme_penalty\n    }\n    option = {\n        name = sol_obs_gen.107.c\n        add_stability = stability_mild_bonus\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.107.a\n    sol_obs_change_stance_tea = { value = 15 }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }\n}",
          "name": {
            "key": "sol_obs_gen.107.a",
            "raw_zh": "随他们去吧。",
            "zh": "随他们去吧。",
            "raw_en": "Let them be.",
            "en": "Let them be."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 15",
                "en": "Increase tea [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 +5",
                "en": "change societal value · traditionalist vs innovative +5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.107.b\n    change_gold_effect = { scale = 2 }\n    add_government_power = government_power_extreme_penalty\n}",
          "name": {
            "key": "sol_obs_gen.107.b",
            "raw_zh": "颁发营业许可，顺便收点费用。",
            "zh": "颁发营业许可，顺便收点费用。",
            "raw_en": "Issue licenses and collect the fees.",
            "en": "Issue licenses and collect the fees."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 2 }",
              "value": "2",
              "amount": "2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +2",
                "en": "Gold scale +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_government_power",
              "raw": "add_government_power = government_power_extreme_penalty",
              "value": "government_power_extreme_penalty",
              "amount": "-10",
              "target": "",
              "summary": {
                "zh": "政府力量 -10",
                "en": "add government power -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.107.c\n    add_stability = stability_mild_bonus\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }\n}",
          "name": {
            "key": "sol_obs_gen.107.c",
            "raw_zh": "把这些聚众闲聊的场所管起来。",
            "zh": "把这些聚众闲聊的场所管起来。",
            "raw_en": "Crack down on these noisy gatherings.",
            "en": "Crack down on these noisy gatherings."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_stability",
              "raw": "add_stability = stability_mild_bonus",
              "value": "stability_mild_bonus",
              "amount": "7",
              "target": "",
              "summary": {
                "zh": "稳定度 +7",
                "en": "add stability +7"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.1",
                "en": "add estate satisfaction · burghers estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 -5",
                "en": "change societal value · traditionalist vs innovative -5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "茶局势可见",
          "en": "tea situation visible"
        },
        {
          "zh": "茶结局尚未确定",
          "en": "tea outcome unsettled"
        },
        {
          "zh": "茶事件 7未处于已见状态",
          "en": "tea event 7 not marked seen"
        },
        {
          "zh": "茶热度 ≥20 占比 >= 20%",
          "en": "tea share at heat ≥20 >= 20%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tea = yes",
            "en": "set variable sol_obs_ev_cd_tea = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tea_7",
          "value": "sol_obs_seen_tea_7",
          "amount": "sol_obs_seen_tea_7",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tea_7",
            "en": "set variable sol_obs_seen_tea_7"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_seen_tea_7 }\n    sol_obs_display_hot20_share_tea >= 0.20\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n    set_variable = sol_obs_seen_tea_7\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 626
    },
    {
      "id": "sol_obs_gen.108",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_gen.108.title",
        "raw_zh": "道德批评",
        "zh": "道德批评",
        "raw_en": "Moral Criticism",
        "en": "Moral Criticism"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.108.desc",
            "raw_zh": "一位深受穷人敬重的传教士把一只彩绘茶罐带上了讲坛。他告诉大家，有户人家为了像街上最有钱的邻居那样请大家喝茶，把过冬用的被褥都送进了当铺。\\n\\n那只茶罐做得很精美，制作者是陶工行会的一位负责人。讲道那天，他就带着几个学徒坐在台下。还没到周末，市集上所有出售他家陶器的店铺就都有了同一个绰号——当铺。",
            "zh": "一位深受穷人敬重的传教士把一只彩绘茶罐带上了讲坛。他告诉大家，有户人家为了像街上最有钱的邻居那样请大家喝茶，把过冬用的被褥都送进了当铺。\\n\\n那只茶罐做得很精美，制作者是陶工行会的一位负责人。讲道那天，他就带着几个学徒坐在台下。还没到周末，市集上所有出售他家陶器的店铺就都有了同一个绰号——当铺。",
            "raw_en": "A preacher much esteemed among the poor now displays a painted tea jar in the pulpit. He tells of the family that pawned its winter bedding to entertain the neighbours in the style of their richest neighbour.\\n\\nThe jar is a fine piece of work. Its maker, a warden of the potters' guild, sat among the congregation with his apprentices. Within the week every stall selling his wares had acquired the unflattering name of the pawnbroker's shop.",
            "en": "A preacher much esteemed among the poor now displays a painted tea jar in the pulpit. He tells of the family that pawned its winter bedding to entertain the neighbours in the style of their richest neighbour.\\n\\nThe jar is a fine piece of work. Its maker, a warden of the potters' guild, sat among the congregation with his apprentices. Within the week every stall selling his wares had acquired the unflattering name of the pawnbroker's shop."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tea",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_ev_cd_tea }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.108 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 276,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "茶局势可见",
              "en": "tea situation visible"
            },
            {
              "zh": "茶结局尚未确定",
              "en": "tea outcome unsettled"
            },
            {
              "zh": "茶事件冷却未生效",
              "en": "tea event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.108 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.108.title\n    desc = sol_obs_gen.108.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tea = yes\n        NOT = { has_variable = sol_obs_outcome_tea }\n        NOT = { has_variable = sol_obs_seen_tea_8 }\n        sol_obs_display_hot20_share_tea >= 0.30\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }\n        set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n        set_variable = sol_obs_seen_tea_8\n    }\n    option = {\n        name = sol_obs_gen.108.a\n        add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_bonus }\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n        change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_left }\n    }\n    option = {\n        name = sol_obs_gen.108.b\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n        add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }\n        change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_right }\n    }\n    option = {\n        name = sol_obs_gen.108.c\n        sol_obs_change_stance_tea = { value = -15 }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.108.a\n    add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_bonus }\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n    change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_left }\n}",
          "name": {
            "key": "sol_obs_gen.108.a",
            "raw_zh": "布道者说得有道理。",
            "zh": "布道者说得有道理。",
            "raw_en": "The preachers have a point.",
            "en": "The preachers have a point."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_bonus }",
              "value": "estate_satisfaction_mild_bonus",
              "amount": "0.1",
              "target": "clergy_estate",
              "summary": {
                "zh": "阶层满意度 · 教士 +0.1",
                "en": "add estate satisfaction · clergy estate +0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.1",
                "en": "add estate satisfaction · burghers estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "spiritualist_vs_humanist",
              "summary": {
                "zh": "社会价值观 · 宗教 ↔ 人文 -5",
                "en": "change societal value · spiritualist vs humanist -5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.108.b\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n    add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }\n    change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_right }\n}",
          "name": {
            "key": "sol_obs_gen.108.b",
            "raw_zh": "这只是正当生意，没什么可指责的。",
            "zh": "这只是正当生意，没什么可指责的。",
            "raw_en": "It is an honest trade; leave them alone.",
            "en": "It is an honest trade; leave them alone."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }",
              "value": "estate_satisfaction_mild_bonus",
              "amount": "0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 +0.1",
                "en": "add estate satisfaction · burghers estate +0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "clergy_estate",
              "summary": {
                "zh": "阶层满意度 · 教士 -0.1",
                "en": "add estate satisfaction · clergy estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "spiritualist_vs_humanist",
              "summary": {
                "zh": "社会价值观 · 宗教 ↔ 人文 +5",
                "en": "change societal value · spiritualist vs humanist +5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.108.c\n    sol_obs_change_stance_tea = { value = -15 }\n}",
          "name": {
            "key": "sol_obs_gen.108.c",
            "raw_zh": "借这个机会给这股风潮降降温。",
            "zh": "借这个机会给这股风潮降降温。",
            "raw_en": "Use the outcry to cool the craze.",
            "en": "Use the outcry to cool the craze."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 15",
                "en": "Decrease tea [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "茶局势可见",
          "en": "tea situation visible"
        },
        {
          "zh": "茶结局尚未确定",
          "en": "tea outcome unsettled"
        },
        {
          "zh": "茶事件 8未处于已见状态",
          "en": "tea event 8 not marked seen"
        },
        {
          "zh": "茶热度 ≥20 占比 >= 30%",
          "en": "tea share at heat ≥20 >= 30%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 教士",
            "en": "event illustration estate effect · clergy estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tea = yes",
            "en": "set variable sol_obs_ev_cd_tea = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tea_8",
          "value": "sol_obs_seen_tea_8",
          "amount": "sol_obs_seen_tea_8",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tea_8",
            "en": "set variable sol_obs_seen_tea_8"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_seen_tea_8 }\n    sol_obs_display_hot20_share_tea >= 0.30\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }\n    set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n    set_variable = sol_obs_seen_tea_8\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 665
    },
    {
      "id": "sol_obs_gen.109",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_gen.109.title",
        "raw_zh": "管制下的走私",
        "zh": "管制下的走私",
        "raw_en": "Smuggling Under Restrictions",
        "en": "Smuggling Under Restrictions"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.109.desc",
            "raw_zh": "新的限制措施生效后，守卫很少再看到有人运整箱茶叶进城。倒是每天早上送进城的木柴格外抢手，哪怕在一年中最热的那几天，也有不少人等在城门口买柴。\\n\\n昨天一辆柴车翻了，几包裹得严严实实的茶叶从掏空的木头里滑了出来。每包茶上都点了一滴彩色的蜡。车夫的账本上写得很清楚，每运进一包带蜡印的茶，守门人就能分到一笔钱。",
            "zh": "新的限制措施生效后，守卫很少再看到有人运整箱茶叶进城。倒是每天早上送进城的木柴格外抢手，哪怕在一年中最热的那几天，也有不少人等在城门口买柴。\\n\\n昨天一辆柴车翻了，几包裹得严严实实的茶叶从掏空的木头里滑了出来。每包茶上都点了一滴彩色的蜡。车夫的账本上写得很清楚，每运进一包带蜡印的茶，守门人就能分到一笔钱。",
            "raw_en": "Under the new restrictions a chest of tea seldom passes the town gate. The loads of firewood brought in each morning, however, seem to find an extraordinary number of willing buyers even in the heat of summer.\\n\\nA cart overturned yesterday and several neatly wrapped packets of tea slipped from the hollow billets. Each bore a dab of coloured wax. The carter's account book records a payment to the gatekeeper for every packet so marked.",
            "en": "Under the new restrictions a chest of tea seldom passes the town gate. The loads of firewood brought in each morning, however, seem to find an extraordinary number of willing buyers even in the heat of summer.\\n\\nA cart overturned yesterday and several neatly wrapped packets of tea slipped from the hollow billets. Each bore a dab of coloured wax. The carter's account book records a payment to the gatekeeper for every packet so marked."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tea",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_ev_cd_tea }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.109 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 277,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "茶局势可见",
              "en": "tea situation visible"
            },
            {
              "zh": "茶结局尚未确定",
              "en": "tea outcome unsettled"
            },
            {
              "zh": "茶事件冷却未生效",
              "en": "tea event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.109 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.109.title\n    desc = sol_obs_gen.109.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tea = yes\n        NOT = { has_variable = sol_obs_outcome_tea }\n        NOT = { has_variable = sol_obs_seen_tea_9 }\n        sol_obs_display_policy_tea = -1\n        sol_obs_display_hot20_share_tea >= 0.15\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n        set_variable = { name = sol_obs_seen_tea_9 value = yes years = 15 }\n    }\n    option = {\n        name = sol_obs_gen.109.a\n        sol_obs_switch_policy_ignore_tea = yes\n        add_government_power = government_power_extreme_penalty\n    }\n    option = {\n        name = sol_obs_gen.109.b\n        sol_obs_change_stance_tea = { value = -15 }\n        add_stability = stability_mild_penalty\n    }\n    option = {\n        name = sol_obs_gen.109.c\n        change_gold_effect = { scale = 2 }\n        add_prestige = prestige_mild_penalty\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.109.a\n    sol_obs_switch_policy_ignore_tea = yes\n    add_government_power = government_power_extreme_penalty\n}",
          "name": {
            "key": "sol_obs_gen.109.a",
            "raw_zh": "既然管不住，干脆取消限制吧。",
            "zh": "既然管不住，干脆取消限制吧。",
            "raw_en": "If it cannot be enforced, lift the restrictions.",
            "en": "If it cannot be enforced, lift the restrictions."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_switch_policy_ignore_tea",
              "raw": "sol_obs_switch_policy_ignore_tea = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "茶叶[sol_obs_policy|e]免费切换为「忽视」",
                "en": "Switch tea [sol_obs_policy|e] to Ignore for free"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "remove_country_modifier",
                  "key": "sol_obs_tea_restrict_mod",
                  "duration": {},
                  "guards": [
                    "limit = {\n    has_country_modifier = sol_obs_tea_restrict_mod\n}"
                  ],
                  "via": "sol_obs_clear_policy_tea"
                },
                {
                  "action": "remove_country_modifier",
                  "key": "sol_obs_tea_promote_mod",
                  "duration": {},
                  "guards": [
                    "limit = {\n    has_country_modifier = sol_obs_tea_promote_mod\n}"
                  ],
                  "via": "sol_obs_clear_policy_tea"
                }
              ],
              "scripts": [
                "sol_obs_switch_policy_ignore_tea",
                "sol_obs_clear_policy_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_SWITCH_POLICY_IGNORE_TEA_GLOBAL",
                "raw_zh": "茶叶[sol_obs_policy|e]免费切换为「忽视」",
                "zh": "茶叶[sol_obs_policy|e]免费切换为「忽视」",
                "raw_en": "Switch tea [sol_obs_policy|e] to Ignore for free",
                "en": "Switch tea [sol_obs_policy|e] to Ignore for free"
              }
            },
            {
              "action": "add_government_power",
              "raw": "add_government_power = government_power_extreme_penalty",
              "value": "government_power_extreme_penalty",
              "amount": "-10",
              "target": "",
              "summary": {
                "zh": "政府力量 -10",
                "en": "add government power -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.109.b\n    sol_obs_change_stance_tea = { value = -15 }\n    add_stability = stability_mild_penalty\n}",
          "name": {
            "key": "sol_obs_gen.109.b",
            "raw_zh": "严厉打击走私，绝不姑息！",
            "zh": "严厉打击走私，绝不姑息！",
            "raw_en": "Enforce the ban to the letter!",
            "en": "Enforce the ban to the letter!"
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 15",
                "en": "Decrease tea [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "add_stability",
              "raw": "add_stability = stability_mild_penalty",
              "value": "stability_mild_penalty",
              "amount": "-7",
              "target": "",
              "summary": {
                "zh": "稳定度 -7",
                "en": "add stability -7"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.109.c\n    change_gold_effect = { scale = 2 }\n    add_prestige = prestige_mild_penalty\n}",
          "name": {
            "key": "sol_obs_gen.109.c",
            "raw_zh": "只要国库也能分到一杯羹，就先睁一只眼闭一只眼吧。",
            "zh": "只要国库也能分到一杯羹，就先睁一只眼闭一只眼吧。",
            "raw_en": "As long as the treasury gets its cut, look the other way.",
            "en": "As long as the treasury gets its cut, look the other way."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 2 }",
              "value": "2",
              "amount": "2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +2",
                "en": "Gold scale +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_prestige",
              "raw": "add_prestige = prestige_mild_penalty",
              "value": "prestige_mild_penalty",
              "amount": "-10",
              "target": "",
              "summary": {
                "zh": "威望 -10",
                "en": "add prestige -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "茶局势可见",
          "en": "tea situation visible"
        },
        {
          "zh": "茶结局尚未确定",
          "en": "tea outcome unsettled"
        },
        {
          "zh": "茶事件 9未处于已见状态",
          "en": "tea event 9 not marked seen"
        },
        {
          "zh": "茶政策 = -1",
          "en": "tea policy = -1"
        },
        {
          "zh": "茶热度 ≥20 占比 >= 15%",
          "en": "tea share at heat ≥20 >= 15%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tea = yes",
            "en": "set variable sol_obs_ev_cd_tea = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_seen_tea_9 value = yes years = 15 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tea_9 = yes",
            "en": "set variable sol_obs_seen_tea_9 = yes"
          },
          "context": [],
          "duration": {
            "years": "15"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_seen_tea_9 }\n    sol_obs_display_policy_tea = -1\n    sol_obs_display_hot20_share_tea >= 0.15\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n    set_variable = { name = sol_obs_seen_tea_9 value = yes years = 15 }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 704
    },
    {
      "id": "sol_obs_gen.110",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_gen.110.title",
        "raw_zh": "街头流传的歌谣",
        "zh": "街头流传的歌谣",
        "raw_en": "Popular Verses and Songs",
        "en": "Popular Verses and Songs"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.110.desc",
            "raw_zh": "市集上，两个歌手唱起了茶商追求陶工女儿的故事，围观的人挤了好几层。每段唱到最后，姑娘总能从茶里挑出一点新毛病，茶商只好答应第二天早上换一种茶再来。\\n\\n乡下的姑娘们把印着歌词的纸装进篮子，带回了家。最近，当地的神职人员发现，歌里那位茶商有了好几个不同的名字。让他们恼火的是，这些名字全都属于本地几位名声很好的年轻人。",
            "zh": "市集上，两个歌手唱起了茶商追求陶工女儿的故事，围观的人挤了好几层。每段唱到最后，姑娘总能从茶里挑出一点新毛病，茶商只好答应第二天早上换一种茶再来。\\n\\n乡下的姑娘们把印着歌词的纸装进篮子，带回了家。最近，当地的神职人员发现，歌里那位茶商有了好几个不同的名字。让他们恼火的是，这些名字全都属于本地几位名声很好的年轻人。",
            "raw_en": "Two singers at the fair draw crowds with a tea merchant's courtship of a potter's daughter. Each verse ends with the girl finding some new fault in the tea, obliging her suitor to call again the following morning.\\n\\nThe printed song has gone home in the baskets of the country girls. To the vexation of the local clergy, the names of several respectable young men of the parish have since found their way into the verses.",
            "en": "Two singers at the fair draw crowds with a tea merchant's courtship of a potter's daughter. Each verse ends with the girl finding some new fault in the tea, obliging her suitor to call again the following morning.\\n\\nThe printed song has gone home in the baskets of the country girls. To the vexation of the local clergy, the names of several respectable young men of the parish have since found their way into the verses."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tea",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_ev_cd_tea }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.110 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 278,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "茶局势可见",
              "en": "tea situation visible"
            },
            {
              "zh": "茶结局尚未确定",
              "en": "tea outcome unsettled"
            },
            {
              "zh": "茶事件冷却未生效",
              "en": "tea event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.110 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.110.title\n    desc = sol_obs_gen.110.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tea = yes\n        NOT = { has_variable = sol_obs_outcome_tea }\n        NOT = { has_variable = sol_obs_seen_tea_10 }\n        sol_obs_display_hot45_share_tea >= 0.20\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n        set_variable = sol_obs_seen_tea_10\n    }\n    option = {\n        name = sol_obs_gen.110.a\n        add_prestige = prestige_mild_bonus\n        add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.110.a\n    add_prestige = prestige_mild_bonus\n    add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }\n}",
          "name": {
            "key": "sol_obs_gen.110.a",
            "raw_zh": "挺有意思的，随他们唱去吧。",
            "zh": "挺有意思的，随他们唱去吧。",
            "raw_en": "Catchy enough—let them sing.",
            "en": "Catchy enough—let them sing."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_prestige",
              "raw": "add_prestige = prestige_mild_bonus",
              "value": "prestige_mild_bonus",
              "amount": "10",
              "target": "",
              "summary": {
                "zh": "威望 +10",
                "en": "add prestige +10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "clergy_estate",
              "summary": {
                "zh": "阶层满意度 · 教士 -0.1",
                "en": "add estate satisfaction · clergy estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "茶局势可见",
          "en": "tea situation visible"
        },
        {
          "zh": "茶结局尚未确定",
          "en": "tea outcome unsettled"
        },
        {
          "zh": "茶事件 10未处于已见状态",
          "en": "tea event 10 not marked seen"
        },
        {
          "zh": "茶热度 ≥45 占比 >= 20%",
          "en": "tea share at heat ≥45 >= 20%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tea = yes",
            "en": "set variable sol_obs_ev_cd_tea = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tea_10",
          "value": "sol_obs_seen_tea_10",
          "amount": "sol_obs_seen_tea_10",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tea_10",
            "en": "set variable sol_obs_seen_tea_10"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_seen_tea_10 }\n    sol_obs_display_hot45_share_tea >= 0.20\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n    set_variable = sol_obs_seen_tea_10\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 743
    },
    {
      "id": "sol_obs_gen.111",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_gen.111.title",
        "raw_zh": "商人联合进货",
        "zh": "商人联合进货",
        "raw_en": "Merchants Pool Their Orders",
        "en": "Merchants Pool Their Orders"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.111.desc",
            "raw_zh": "[target_market.GetName]的茶商每开一箱茶都担心赔钱。店里潮气重，茶叶放上几天就会串味。过去，哪怕是生意最好的旅店，也没法赶在茶叶变味之前用完一整箱。\\n\\n现在，出门在外的旅客住店时都习惯要一壶茶。旅店老板们聚在行会大厅，和茶商约好定期送货。每次一到货，大家就围着茶箱当场分茶，再拿出平时装茶样的小锡罐，把自己那份带回去。",
            "zh": "[target_market.GetName]的茶商每开一箱茶都担心赔钱。店里潮气重，茶叶放上几天就会串味。过去，哪怕是生意最好的旅店，也没法赶在茶叶变味之前用完一整箱。\\n\\n现在，出门在外的旅客住店时都习惯要一壶茶。旅店老板们聚在行会大厅，和茶商约好定期送货。每次一到货，大家就围着茶箱当场分茶，再拿出平时装茶样的小锡罐，把自己那份带回去。",
            "raw_en": "The tea dealers of [target_market.GetName] have long complained of losses when a chest lies open in a damp shop. No single inn could use up the contents before the leaf had taken on the smell of the place.\\n\\nAs tea becomes customary for travellers, the innkeepers have met at the guildhall. They have subscribed for regular deliveries, each chest to be divided on arrival and the shares carried off in their own small sample tins.",
            "en": "The tea dealers of [target_market.GetName] have long complained of losses when a chest lies open in a damp shop. No single inn could use up the contents before the leaf had taken on the smell of the place.\\n\\nAs tea becomes customary for travellers, the innkeepers have met at the guildhall. They have subscribed for regular deliveries, each chest to be divided on arrival and the shares carried off in their own small sample tins."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tea",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_ev_cd_tea }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.111 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 279,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "茶局势可见",
              "en": "tea situation visible"
            },
            {
              "zh": "茶结局尚未确定",
              "en": "tea outcome unsettled"
            },
            {
              "zh": "茶事件冷却未生效",
              "en": "tea event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.111 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.111.title\n    desc = sol_obs_gen.111.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tea = yes\n        NOT = { has_variable = sol_obs_outcome_tea }\n        NOT = { has_variable = sol_obs_seen_tea_11 }\n        any_owned_location = { is_market_center = yes }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n        set_variable = { name = sol_obs_seen_tea_11 value = yes years = 10 }\n        random_owned_location = {\n            limit = { is_market_center = yes exists = market }\n            market = { save_scope_as = target_market }\n        }\n    }\n    option = {\n        name = sol_obs_gen.111.a\n        if = {\n            limit = {\n                exists = scope:target_market\n            }\n            scope:target_market = {\n                add_temporary_demand = {\n                    type = demand:sol_obs_tea_market_surge\n                    years = 10\n                }\n            }\n        }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.111.a\n    if = {\n        limit = {\n            exists = scope:target_market\n        }\n        scope:target_market = {\n            add_temporary_demand = {\n                type = demand:sol_obs_tea_market_surge\n                years = 10\n            }\n        }\n    }\n}",
          "name": {
            "key": "sol_obs_gen.111.a",
            "raw_zh": "好吧，这会推高当地的需求。",
            "zh": "好吧，这会推高当地的需求。",
            "raw_en": "Very well—that will keep demand high.",
            "en": "Very well—that will keep demand high."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_temporary_demand",
              "raw": "add_temporary_demand = {\n    type = demand:sol_obs_tea_market_surge\n    years = 10\n}",
              "value": "",
              "amount": "",
              "target": "sol_obs_tea_market_surge",
              "summary": {
                "zh": "临时市场需求",
                "en": "add temporary demand"
              },
              "context": [
                {
                  "zh": "若 (存在 = scope:target_market)",
                  "en": "if (exists = scope:target market)"
                },
                {
                  "zh": "scope:target_market",
                  "en": "scope:target market"
                }
              ],
              "duration": {
                "years": "10"
              },
              "refs": [
                {
                  "action": "add_temporary_demand",
                  "key": "sol_obs_tea_market_surge",
                  "duration": {
                    "years": "10"
                  },
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "茶局势可见",
          "en": "tea situation visible"
        },
        {
          "zh": "茶结局尚未确定",
          "en": "tea outcome unsettled"
        },
        {
          "zh": "茶事件 11未处于已见状态",
          "en": "tea event 11 not marked seen"
        },
        {
          "zh": "存在自有地点 (市场中心)",
          "en": "any owned location (is market center)"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tea = yes",
            "en": "set variable sol_obs_ev_cd_tea = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_seen_tea_11 value = yes years = 10 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tea_11 = yes",
            "en": "set variable sol_obs_seen_tea_11 = yes"
          },
          "context": [],
          "duration": {
            "years": "10"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "save_scope_as",
          "raw": "save_scope_as = target_market",
          "value": "target_market",
          "amount": "target_market",
          "target": "",
          "summary": {
            "zh": "保存目标 target_market",
            "en": "save scope as target_market"
          },
          "context": [
            {
              "zh": "随机自有地点 (市场中心 且 存在 = 市场)",
              "en": "random owned location (is market center and exists = market)"
            },
            {
              "zh": "市场",
              "en": "market"
            }
          ],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tea = yes\n    NOT = { has_variable = sol_obs_outcome_tea }\n    NOT = { has_variable = sol_obs_seen_tea_11 }\n    any_owned_location = { is_market_center = yes }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tea value = yes months = 18 }\n    set_variable = { name = sol_obs_seen_tea_11 value = yes years = 10 }\n    random_owned_location = {\n        limit = { is_market_center = yes exists = market }\n        market = { save_scope_as = target_market }\n    }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 771
    },
    {
      "id": "sol_obs_gen.201",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_gen.201.title",
        "raw_zh": "港口的新货物",
        "zh": "港口的新货物",
        "raw_en": "New Cargo at the Wharves",
        "en": "New Cargo at the Wharves"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.201.desc",
            "raw_zh": "刚进港的商船上堆着一大卷一大卷的烟草，烟叶拧得太紧，海关人员起初把它们全登记成了缆绳。直到船长从一卷上切下薄薄一片，递给领航员装进烟斗，大家才看清那是什么。\\n\\n货还没过秤，这件事就传到了首都。几位店主特地赶到码头来看货。船上的小水手正跨坐在一盘烟草上，拿着平时割缆绳的宽刃刀，给他们一人切下一片样品。",
            "zh": "刚进港的商船上堆着一大卷一大卷的烟草，烟叶拧得太紧，海关人员起初把它们全登记成了缆绳。直到船长从一卷上切下薄薄一片，递给领航员装进烟斗，大家才看清那是什么。\\n\\n货还没过秤，这件事就传到了首都。几位店主特地赶到码头来看货。船上的小水手正跨坐在一盘烟草上，拿着平时割缆绳的宽刃刀，给他们一人切下一片样品。",
            "raw_en": "A ship lately arrived has brought great rolls of tobacco, so tightly twisted that the customs men entered them at first among the cordage. The master cut a slice from one and offered it to the pilot for his pipe.\\n\\nBefore the cargo was weighed the tale had reached the capital. The ship's boy now sits astride a coil on the quay, cutting samples for the visiting shopkeepers with the broad knife he uses on the rigging.",
            "en": "A ship lately arrived has brought great rolls of tobacco, so tightly twisted that the customs men entered them at first among the cordage. The master cut a slice from one and offered it to the pilot for his pipe.\\n\\nBefore the cargo was weighed the tale had reached the capital. The ship's boy now sits astride a coil on the quay, cutting samples for the visiting shopkeepers with the broad knife he uses on the rigging."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tobacco",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_ev_cd_tobacco }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.201 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 471,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "烟草局势可见",
              "en": "tobacco situation visible"
            },
            {
              "zh": "烟草结局尚未确定",
              "en": "tobacco outcome unsettled"
            },
            {
              "zh": "烟草事件冷却未生效",
              "en": "tobacco event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.201 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.201.title\n    desc = sol_obs_gen.201.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tobacco = yes\n        NOT = { has_variable = sol_obs_outcome_tobacco }\n        NOT = { has_variable = sol_obs_seen_tobacco_1 }\n        has_ports = yes\n        sol_obs_display_hot20_share_tobacco < 0.45\n        capital ?= { is_land = yes has_owner = yes }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n        set_variable = sol_obs_seen_tobacco_1\n    }\n    option = {\n        name = sol_obs_gen.201.a\n        sol_obs_pulse_capital_tobacco = { value = 12 }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.201.a\n    sol_obs_pulse_capital_tobacco = { value = 12 }\n}",
          "name": {
            "key": "sol_obs_gen.201.a",
            "raw_zh": "那就看看大家喜不喜欢吧。",
            "zh": "那就看看大家喜不喜欢吧。",
            "raw_en": "Let us see what the city makes of it.",
            "en": "Let us see what the city makes of it."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_pulse_capital_tobacco",
              "raw": "sol_obs_pulse_capital_tobacco = { value = 12 }",
              "value": "12",
              "amount": "12",
              "target": "",
              "summary": {
                "zh": "首都烟草[sol_obs_heat|e]提高 12",
                "en": "Increase tobacco [sol_obs_heat|e] in the capital by 12"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_pulse_capital_tobacco",
                "sol_obs_pulse_tobacco",
                "sol_obs_commit_heat_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_PULSE_CAPITAL_TOBACCO_GLOBAL",
                "raw_zh": "首都烟草[sol_obs_heat|e]提高 $VALUE|0Y$",
                "zh": "首都烟草[sol_obs_heat|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tobacco [sol_obs_heat|e] in the capital by $VALUE|0Y$",
                "en": "Increase tobacco [sol_obs_heat|e] in the capital by $VALUE|0Y$"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "烟草局势可见",
          "en": "tobacco situation visible"
        },
        {
          "zh": "烟草结局尚未确定",
          "en": "tobacco outcome unsettled"
        },
        {
          "zh": "烟草事件 1未处于已见状态",
          "en": "tobacco event 1 not marked seen"
        },
        {
          "zh": "拥有港口",
          "en": "has ports"
        },
        {
          "zh": "烟草热度 ≥20 占比 < 45%",
          "en": "tobacco share at heat ≥20 < 45%"
        },
        {
          "zh": "首都 (陆地 · 有所有者)",
          "en": "capital (is land · has owner)"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tobacco = yes",
            "en": "set variable sol_obs_ev_cd_tobacco = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tobacco_1",
          "value": "sol_obs_seen_tobacco_1",
          "amount": "sol_obs_seen_tobacco_1",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tobacco_1",
            "en": "set variable sol_obs_seen_tobacco_1"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_seen_tobacco_1 }\n    has_ports = yes\n    sol_obs_display_hot20_share_tobacco < 0.45\n    capital ?= { is_land = yes has_owner = yes }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n    set_variable = sol_obs_seen_tobacco_1\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 812
    },
    {
      "id": "sol_obs_gen.202",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_gen.202.title",
        "raw_zh": "宫廷的新时尚",
        "zh": "宫廷的新时尚",
        "raw_en": "A Novelty at Court",
        "en": "A Novelty at Court"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.202.desc",
            "raw_zh": "廷臣们在大厅里等候接见，已经站了很久。有人从绣花的袖口里摸出一只小金盒，递给身边的朋友。没过多久，盒子就传了一圈。里面装着磨得像面粉一样细的鼻烟，打开盖子就能闻到一股玫瑰油的香味。\\n\\n年轻的廷臣最近很喜欢请身边的人也捏上一小撮。昨天的接见仪式上，外国使节刚刚展开国书，站在最前排的贵族就一个接一个打起了喷嚏，好半天都没能停下来。",
            "zh": "廷臣们在大厅里等候接见，已经站了很久。有人从绣花的袖口里摸出一只小金盒，递给身边的朋友。没过多久，盒子就传了一圈。里面装着磨得像面粉一样细的鼻烟，打开盖子就能闻到一股玫瑰油的香味。\\n\\n年轻的廷臣最近很喜欢请身边的人也捏上一小撮。昨天的接见仪式上，外国使节刚刚展开国书，站在最前排的贵族就一个接一个打起了喷嚏，好半天都没能停下来。",
            "raw_en": "A little gold box has made the round of our court, passing from one embroidered cuff to the next during the long wait for an audience. It contains tobacco ground as fine as flour and scented with oil of roses.\\n\\nYoung courtiers have taken to offering a pinch to their neighbours. At yesterday's reception a foreign envoy had just unfolded his credentials when a prodigious fit of sneezing overtook the entire front rank of the nobility.",
            "en": "A little gold box has made the round of our court, passing from one embroidered cuff to the next during the long wait for an audience. It contains tobacco ground as fine as flour and scented with oil of roses.\\n\\nYoung courtiers have taken to offering a pinch to their neighbours. At yesterday's reception a foreign envoy had just unfolded his credentials when a prodigious fit of sneezing overtook the entire front rank of the nobility."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tobacco",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_ev_cd_tobacco }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.202 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 472,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "烟草局势可见",
              "en": "tobacco situation visible"
            },
            {
              "zh": "烟草结局尚未确定",
              "en": "tobacco outcome unsettled"
            },
            {
              "zh": "烟草事件冷却未生效",
              "en": "tobacco event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.202 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.202.title\n    desc = sol_obs_gen.202.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tobacco = yes\n        NOT = { has_variable = sol_obs_outcome_tobacco }\n        NOT = { has_variable = sol_obs_seen_tobacco_2 }\n        sol_obs_display_hot20_share_tobacco < 0.45\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:nobles_estate background = estate_type:nobles_estate }\n        set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n        set_variable = sol_obs_seen_tobacco_2\n    }\n    option = {\n        name = sol_obs_gen.202.a\n        sol_obs_change_stance_tobacco = { value = 15 }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }\n    }\n    option = {\n        name = sol_obs_gen.202.b\n        add_government_power = government_power_extreme_bonus\n        add_estate_satisfaction = { type = estate_type:nobles_estate value = estate_satisfaction_mild_penalty }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.202.a\n    sol_obs_change_stance_tobacco = { value = 15 }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }\n}",
          "name": {
            "key": "sol_obs_gen.202.a",
            "raw_zh": "在宫廷中引入这种新风尚。",
            "zh": "在宫廷中引入这种新风尚。",
            "raw_en": "Introduce it at court.",
            "en": "Introduce it at court."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tobacco",
              "raw": "sol_obs_change_stance_tobacco = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 15",
                "en": "Increase tobacco [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TOBACCO_GLOBAL",
                "raw_zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 +5",
                "en": "change societal value · traditionalist vs innovative +5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.202.b\n    add_government_power = government_power_extreme_bonus\n    add_estate_satisfaction = { type = estate_type:nobles_estate value = estate_satisfaction_mild_penalty }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }\n}",
          "name": {
            "key": "sol_obs_gen.202.b",
            "raw_zh": "宫廷有宫廷的规矩，别搞这些花样。",
            "zh": "宫廷有宫廷的规矩，别搞这些花样。",
            "raw_en": "The court has its own traditions.",
            "en": "The court has its own traditions."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_government_power",
              "raw": "add_government_power = government_power_extreme_bonus",
              "value": "government_power_extreme_bonus",
              "amount": "10",
              "target": "",
              "summary": {
                "zh": "政府力量 +10",
                "en": "add government power +10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:nobles_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "nobles_estate",
              "summary": {
                "zh": "阶层满意度 · 贵族 -0.1",
                "en": "add estate satisfaction · nobles estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 -5",
                "en": "change societal value · traditionalist vs innovative -5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "烟草局势可见",
          "en": "tobacco situation visible"
        },
        {
          "zh": "烟草结局尚未确定",
          "en": "tobacco outcome unsettled"
        },
        {
          "zh": "烟草事件 2未处于已见状态",
          "en": "tobacco event 2 not marked seen"
        },
        {
          "zh": "烟草热度 ≥20 占比 < 45%",
          "en": "tobacco share at heat ≥20 < 45%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:nobles_estate background = estate_type:nobles_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 贵族",
            "en": "event illustration estate effect · nobles estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tobacco = yes",
            "en": "set variable sol_obs_ev_cd_tobacco = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tobacco_2",
          "value": "sol_obs_seen_tobacco_2",
          "amount": "sol_obs_seen_tobacco_2",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tobacco_2",
            "en": "set variable sol_obs_seen_tobacco_2"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_seen_tobacco_2 }\n    sol_obs_display_hot20_share_tobacco < 0.45\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:nobles_estate background = estate_type:nobles_estate }\n    set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n    set_variable = sol_obs_seen_tobacco_2\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 841
    },
    {
      "id": "sol_obs_gen.203",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_gen.203.title",
        "raw_zh": "医生的争论",
        "zh": "医生的争论",
        "raw_en": "The Physicians' Debate",
        "en": "The Physicians' Debate"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.203.desc",
            "raw_zh": "一家药店在橱窗里挂出了烟草植株的画像，旁边列出了一长串病名。按照一位名医的说法，吸几口烟就能治疗这些病。店里几罐烟叶卖得飞快，药剂师又雇了一名学徒。\\n\\n另一位医生最近发表了对长期吸烟者的观察记录。他发现，这些人经常脸色苍白，双手发抖，还总是胃里不舒服。报告里提到次数最多的几个年轻人，正是每天给那位名医加工烟叶的学徒。",
            "zh": "一家药店在橱窗里挂出了烟草植株的画像，旁边列出了一长串病名。按照一位名医的说法，吸几口烟就能治疗这些病。店里几罐烟叶卖得飞快，药剂师又雇了一名学徒。\\n\\n另一位医生最近发表了对长期吸烟者的观察记录。他发现，这些人经常脸色苍白，双手发抖，还总是胃里不舒服。报告里提到次数最多的几个年轻人，正是每天给那位名医加工烟叶的学徒。",
            "raw_en": "An apothecary has hung a painting of the tobacco plant in his window, with a list of the many infirmities for which a celebrated physician prescribes its smoke. The leaves in his jars have sold so briskly that he has taken on another apprentice.\\n\\nAnother physician has published observations upon the pale faces, trembling hands and unsettled stomachs of habitual smokers. His principal subjects were the young men employed in the preparation of the first doctor's remedy.",
            "en": "An apothecary has hung a painting of the tobacco plant in his window, with a list of the many infirmities for which a celebrated physician prescribes its smoke. The leaves in his jars have sold so briskly that he has taken on another apprentice.\\n\\nAnother physician has published observations upon the pale faces, trembling hands and unsettled stomachs of habitual smokers. His principal subjects were the young men employed in the preparation of the first doctor's remedy."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tobacco",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_ev_cd_tobacco }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.203 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 473,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "烟草局势可见",
              "en": "tobacco situation visible"
            },
            {
              "zh": "烟草结局尚未确定",
              "en": "tobacco outcome unsettled"
            },
            {
              "zh": "烟草事件冷却未生效",
              "en": "tobacco event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.203 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.203.title\n    desc = sol_obs_gen.203.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tobacco = yes\n        NOT = { has_variable = sol_obs_outcome_tobacco }\n        NOT = { has_variable = sol_obs_seen_tobacco_3 }\n        sol_obs_display_hot20_share_tobacco < 0.50\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }\n        set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n        set_variable = sol_obs_seen_tobacco_3\n    }\n    option = {\n        name = sol_obs_gen.203.a\n        sol_obs_change_stance_tobacco = { value = 15 }\n    }\n    option = {\n        name = sol_obs_gen.203.b\n        sol_obs_change_stance_tobacco = { value = -15 }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.203.a\n    sol_obs_change_stance_tobacco = { value = 15 }\n}",
          "name": {
            "key": "sol_obs_gen.203.a",
            "raw_zh": "听起来不错，反正总比整天喝酒强。",
            "zh": "听起来不错，反正总比整天喝酒强。",
            "raw_en": "Sounds promising—surely better than drinking all day.",
            "en": "Sounds promising—surely better than drinking all day."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tobacco",
              "raw": "sol_obs_change_stance_tobacco = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 15",
                "en": "Increase tobacco [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TOBACCO_GLOBAL",
                "raw_zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.203.b\n    sol_obs_change_stance_tobacco = { value = -15 }\n}",
          "name": {
            "key": "sol_obs_gen.203.b",
            "raw_zh": "为了健康着想，还是听从警告吧。",
            "zh": "为了健康着想，还是听从警告吧。",
            "raw_en": "Better heed the warnings for everyone's health.",
            "en": "Better heed the warnings for everyone's health."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tobacco",
              "raw": "sol_obs_change_stance_tobacco = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 15",
                "en": "Decrease tobacco [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TOBACCO_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "烟草局势可见",
          "en": "tobacco situation visible"
        },
        {
          "zh": "烟草结局尚未确定",
          "en": "tobacco outcome unsettled"
        },
        {
          "zh": "烟草事件 3未处于已见状态",
          "en": "tobacco event 3 not marked seen"
        },
        {
          "zh": "烟草热度 ≥20 占比 < 50%",
          "en": "tobacco share at heat ≥20 < 50%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 教士",
            "en": "event illustration estate effect · clergy estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tobacco = yes",
            "en": "set variable sol_obs_ev_cd_tobacco = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tobacco_3",
          "value": "sol_obs_seen_tobacco_3",
          "amount": "sol_obs_seen_tobacco_3",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tobacco_3",
            "en": "set variable sol_obs_seen_tobacco_3"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_seen_tobacco_3 }\n    sol_obs_display_hot20_share_tobacco < 0.50\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }\n    set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n    set_variable = sol_obs_seen_tobacco_3\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 875
    },
    {
      "id": "sol_obs_gen.204",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_gen.204.title",
        "raw_zh": "资金外流",
        "zh": "资金外流",
        "raw_en": "Outflow of Coin",
        "en": "Outflow of Coin"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.204.desc",
            "raw_zh": "我国虽然不种烟草，却有不少人靠切烟丝和磨鼻烟养家。为了按时交付城里商人订购的那批货，河边的磨坊一直忙到深夜，住在对岸的人躺在床上都能听见磨盘转动的声音。\\n\\n磨坊主用小额铜币给工人发工资，到国外买烟叶却得付白银。铸币厂的主管报告说，烟草商人也开始向银匠收购银块，出价比铸币厂能给的最高价还高。",
            "zh": "我国虽然不种烟草，却有不少人靠切烟丝和磨鼻烟养家。为了按时交付城里商人订购的那批货，河边的磨坊一直忙到深夜，住在对岸的人躺在床上都能听见磨盘转动的声音。\\n\\n磨坊主用小额铜币给工人发工资，到国外买烟叶却得付白银。铸币厂的主管报告说，烟草商人也开始向银匠收购银块，出价比铸币厂能给的最高价还高。",
            "raw_en": "Though we grow no tobacco, the cutting of the leaf and the grinding of snuff now employ many of our people. The mills along the river work late into the night to fill the orders of the town dealers.\\n\\nTheir owners pay the hands in small copper coin. For the purchase of leaf abroad they require silver, and our mint master reports that merchants are offering the silversmiths a better price for bullion than he can give.",
            "en": "Though we grow no tobacco, the cutting of the leaf and the grinding of snuff now employ many of our people. The mills along the river work late into the night to fill the orders of the town dealers.\\n\\nTheir owners pay the hands in small copper coin. For the purchase of leaf abroad they require silver, and our mint master reports that merchants are offering the silversmiths a better price for bullion than he can give."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tobacco",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_ev_cd_tobacco }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.204 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 474,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "烟草局势可见",
              "en": "tobacco situation visible"
            },
            {
              "zh": "烟草结局尚未确定",
              "en": "tobacco outcome unsettled"
            },
            {
              "zh": "烟草事件冷却未生效",
              "en": "tobacco event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.204 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.204.title\n    desc = sol_obs_gen.204.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tobacco = yes\n        NOT = { has_variable = sol_obs_outcome_tobacco }\n        NOT = { has_variable = sol_obs_seen_tobacco_4 }\n        sol_obs_display_hot20_share_tobacco >= 0.25\n        NOT = { any_owned_location = { raw_material ?= goods:tobacco } }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n        set_variable = sol_obs_seen_tobacco_4\n    }\n    option = {\n        name = sol_obs_gen.204.a\n        change_gold_effect = { scale = 2 }\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n        if = {\n            limit = {\n                current_age_or_later = { age = age_4_reformation }\n            }\n            change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_left }\n        }\n        else = {\n            change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_right }\n        }\n    }\n    option = {\n        name = sol_obs_gen.204.b\n        sol_obs_change_stance_tobacco = { value = -15 }\n    }\n    option = {\n        name = sol_obs_gen.204.c\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n        change_gold_effect = { scale = -2 }\n        if = {\n            limit = {\n                current_age_or_later = { age = age_4_reformation }\n            }\n            change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_right }\n        }\n        else = {\n            change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_left }\n        }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.204.a\n    change_gold_effect = { scale = 2 }\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n    if = {\n        limit = {\n            current_age_or_later = { age = age_4_reformation }\n        }\n        change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_left }\n    }\n    else = {\n        change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_right }\n    }\n}",
          "name": {
            "key": "sol_obs_gen.204.a",
            "raw_zh": "对这种进口商品加征关税。",
            "zh": "对这种进口商品加征关税。",
            "raw_en": "Tax the imports.",
            "en": "Tax the imports."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 2 }",
              "value": "2",
              "amount": "2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +2",
                "en": "Gold scale +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.1",
                "en": "add estate satisfaction · burghers estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "mercantilism_vs_free_trade",
              "summary": {
                "zh": "社会价值观 · 重商 ↔ 自由贸易 -5",
                "en": "change societal value · mercantilism vs free trade -5"
              },
              "context": [
                {
                  "zh": "若 (所处时代不早于 宗教改革时代)",
                  "en": "if (current age or later age 4 reformation)"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "capital_economy_vs_traditional_economy",
              "summary": {
                "zh": "社会价值观 · 资本经济 ↔ 传统经济 +5",
                "en": "change societal value · capital economy vs traditional economy +5"
              },
              "context": [
                {
                  "zh": "否则",
                  "en": "else"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.204.b\n    sol_obs_change_stance_tobacco = { value = -15 }\n}",
          "name": {
            "key": "sol_obs_gen.204.b",
            "raw_zh": "鼓励民众减少在这方面的开销。",
            "zh": "鼓励民众减少在这方面的开销。",
            "raw_en": "Encourage people to spend less on it.",
            "en": "Encourage people to spend less on it."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tobacco",
              "raw": "sol_obs_change_stance_tobacco = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 15",
                "en": "Decrease tobacco [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TOBACCO_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.204.c\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n    change_gold_effect = { scale = -2 }\n    if = {\n        limit = {\n            current_age_or_later = { age = age_4_reformation }\n        }\n        change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_right }\n    }\n    else = {\n        change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_left }\n    }\n}",
          "name": {
            "key": "sol_obs_gen.204.c",
            "raw_zh": "别去干扰自由贸易。",
            "zh": "别去干扰自由贸易。",
            "raw_en": "Leave trade alone.",
            "en": "Leave trade alone."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }",
              "value": "estate_satisfaction_mild_bonus",
              "amount": "0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 +0.1",
                "en": "add estate satisfaction · burghers estate +0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = -2 }",
              "value": "-2",
              "amount": "-2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 -2",
                "en": "Gold scale -2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "mercantilism_vs_free_trade",
              "summary": {
                "zh": "社会价值观 · 重商 ↔ 自由贸易 +5",
                "en": "change societal value · mercantilism vs free trade +5"
              },
              "context": [
                {
                  "zh": "若 (所处时代不早于 宗教改革时代)",
                  "en": "if (current age or later age 4 reformation)"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "capital_economy_vs_traditional_economy",
              "summary": {
                "zh": "社会价值观 · 资本经济 ↔ 传统经济 -5",
                "en": "change societal value · capital economy vs traditional economy -5"
              },
              "context": [
                {
                  "zh": "否则",
                  "en": "else"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "烟草局势可见",
          "en": "tobacco situation visible"
        },
        {
          "zh": "烟草结局尚未确定",
          "en": "tobacco outcome unsettled"
        },
        {
          "zh": "烟草事件 4未处于已见状态",
          "en": "tobacco event 4 not marked seen"
        },
        {
          "zh": "烟草热度 ≥20 占比 >= 25%",
          "en": "tobacco share at heat ≥20 >= 25%"
        },
        {
          "zh": "非(存在自有地点 (原料 ?= 烟草))",
          "en": "not (any owned location (raw material ?= goods:tobacco))"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tobacco = yes",
            "en": "set variable sol_obs_ev_cd_tobacco = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tobacco_4",
          "value": "sol_obs_seen_tobacco_4",
          "amount": "sol_obs_seen_tobacco_4",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tobacco_4",
            "en": "set variable sol_obs_seen_tobacco_4"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_seen_tobacco_4 }\n    sol_obs_display_hot20_share_tobacco >= 0.25\n    NOT = { any_owned_location = { raw_material ?= goods:tobacco } }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n    set_variable = sol_obs_seen_tobacco_4\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 906
    },
    {
      "id": "sol_obs_gen.205",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_gen.205.title",
        "raw_zh": "市场短缺",
        "zh": "市场短缺",
        "raw_en": "Shortage in the Market",
        "en": "Shortage in the Market"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.205.desc",
            "raw_zh": "烟草越来越难买了。过去够一名工人抽上一个星期的烟砖，现在得花掉他一天的大半工钱。酒馆里，一桌人轮流抽同一支烟斗，传到最后，斗钵已经烫得拿不住了。\\n\\n今天早上，一群气愤的顾客围住了一个小贩。他卖的烟丝价格低得出奇。治安员把他袋里的东西倒在鼓面上，拨开薄薄一层好烟丝，底下露出了一把切碎的卷心菜叶。",
            "zh": "烟草越来越难买了。过去够一名工人抽上一个星期的烟砖，现在得花掉他一天的大半工钱。酒馆里，一桌人轮流抽同一支烟斗，传到最后，斗钵已经烫得拿不住了。\\n\\n今天早上，一群气愤的顾客围住了一个小贩。他卖的烟丝价格低得出奇。治安员把他袋里的东西倒在鼓面上，拨开薄薄一层好烟丝，底下露出了一把切碎的卷心菜叶。",
            "raw_en": "So scarce has tobacco become that a plug which once lasted a labourer a week now sells for the better part of his day's wages. One pipe goes round a tavern table until the bowl is too hot to hold.\\n\\nThis morning an angry crowd detained a pedlar whose wares seemed remarkably cheap. The beadle emptied his pouch upon a drumhead. Beneath a thin dressing of good tobacco lay a handful of chopped cabbage leaves.",
            "en": "So scarce has tobacco become that a plug which once lasted a labourer a week now sells for the better part of his day's wages. One pipe goes round a tavern table until the bowl is too hot to hold.\\n\\nThis morning an angry crowd detained a pedlar whose wares seemed remarkably cheap. The beadle emptied his pouch upon a drumhead. Beneath a thin dressing of good tobacco lay a handful of chopped cabbage leaves."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tobacco",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_ev_cd_tobacco }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.205 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 475,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "烟草局势可见",
              "en": "tobacco situation visible"
            },
            {
              "zh": "烟草结局尚未确定",
              "en": "tobacco outcome unsettled"
            },
            {
              "zh": "烟草事件冷却未生效",
              "en": "tobacco event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.205 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.205.title\n    desc = sol_obs_gen.205.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tobacco = yes\n        NOT = { has_variable = sol_obs_outcome_tobacco }\n        NOT = { has_variable = sol_obs_seen_tobacco_5 }\n        sol_obs_display_market_demand_tobacco > 0\n        sol_obs_display_market_fulfillment_tobacco < 0.45\n        sol_obs_display_hot20_share_tobacco >= 0.15\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:peasants_estate background = estate_type:peasants_estate }\n        set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n        set_variable = { name = sol_obs_seen_tobacco_5 value = yes years = 15 }\n    }\n    option = {\n        name = sol_obs_gen.205.a\n        change_gold_effect = { scale = -2 }\n    }\n    option = {\n        name = sol_obs_gen.205.b\n        sol_obs_change_stance_tobacco = { value = -15 }\n        add_estate_satisfaction = { type = estate_type:peasants_estate value = estate_satisfaction_mild_penalty }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.205.a\n    change_gold_effect = { scale = -2 }\n}",
          "name": {
            "key": "sol_obs_gen.205.a",
            "raw_zh": "由国库出资采购，稳住市场供应。",
            "zh": "由国库出资采购，稳住市场供应。",
            "raw_en": "Fund emergency purchases to steady the market.",
            "en": "Fund emergency purchases to steady the market."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = -2 }",
              "value": "-2",
              "amount": "-2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 -2",
                "en": "Gold scale -2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.205.b\n    sol_obs_change_stance_tobacco = { value = -15 }\n    add_estate_satisfaction = { type = estate_type:peasants_estate value = estate_satisfaction_mild_penalty }\n}",
          "name": {
            "key": "sol_obs_gen.205.b",
            "raw_zh": "既然买不到，正好趁机戒了吧。",
            "zh": "既然买不到，正好趁机戒了吧。",
            "raw_en": "If it is out of stock, perhaps they can do without.",
            "en": "If it is out of stock, perhaps they can do without."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tobacco",
              "raw": "sol_obs_change_stance_tobacco = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 15",
                "en": "Decrease tobacco [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TOBACCO_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:peasants_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "peasants_estate",
              "summary": {
                "zh": "阶层满意度 · 农民 -0.1",
                "en": "add estate satisfaction · peasants estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "烟草局势可见",
          "en": "tobacco situation visible"
        },
        {
          "zh": "烟草结局尚未确定",
          "en": "tobacco outcome unsettled"
        },
        {
          "zh": "烟草事件 5未处于已见状态",
          "en": "tobacco event 5 not marked seen"
        },
        {
          "zh": "烟草市场需求 > 0",
          "en": "tobacco market demand > 0"
        },
        {
          "zh": "烟草市场满足率 < 45%",
          "en": "tobacco market fulfillment < 45%"
        },
        {
          "zh": "烟草热度 ≥20 占比 >= 15%",
          "en": "tobacco share at heat ≥20 >= 15%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:peasants_estate background = estate_type:peasants_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 农民",
            "en": "event illustration estate effect · peasants estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tobacco = yes",
            "en": "set variable sol_obs_ev_cd_tobacco = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_seen_tobacco_5 value = yes years = 15 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tobacco_5 = yes",
            "en": "set variable sol_obs_seen_tobacco_5 = yes"
          },
          "context": [],
          "duration": {
            "years": "15"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_seen_tobacco_5 }\n    sol_obs_display_market_demand_tobacco > 0\n    sol_obs_display_market_fulfillment_tobacco < 0.45\n    sol_obs_display_hot20_share_tobacco >= 0.15\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:peasants_estate background = estate_type:peasants_estate }\n    set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n    set_variable = { name = sol_obs_seen_tobacco_5 value = yes years = 15 }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 962
    },
    {
      "id": "sol_obs_gen.206",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_gen.206.title",
        "raw_zh": "产区的抢购潮",
        "zh": "产区的抢购潮",
        "raw_en": "Boom in the Producing Regions",
        "en": "Boom in the Producing Regions"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.206.desc",
            "raw_zh": "烟田下方的河面上停满了外国商船，船长们都想抢先挑走今年最好的烟叶。去年有位买家一直等到烟叶烤好才付钱，今年烟叶还青着，刚挂进棚子，他就付清了货款。\\n\\n种植户用这笔钱扩建了烤烟房。给国内各城镇供货的烟草商平时都在产地收购烟叶，搓成绳状出售。最近，他们却常常等在水边，从水手手里零零散散地买回几捆烟叶。",
            "zh": "烟田下方的河面上停满了外国商船，船长们都想抢先挑走今年最好的烟叶。去年有位买家一直等到烟叶烤好才付钱，今年烟叶还青着，刚挂进棚子，他就付清了货款。\\n\\n种植户用这笔钱扩建了烤烟房。给国内各城镇供货的烟草商平时都在产地收购烟叶，搓成绳状出售。最近，他们却常常等在水边，从水手手里零零散散地买回几捆烟叶。",
            "raw_en": "Foreign ships lie at anchor below our tobacco fields, their masters vying for first choice of the crop. A buyer who waited last year for cured leaf has this year paid for it while it hangs green in the sheds.\\n\\nThe growers are extending their barns with the proceeds. Our own tobacconists, who twist the leaf into ropes for sale in the towns, have taken to buying back odd bundles from the sailors at the water's edge.",
            "en": "Foreign ships lie at anchor below our tobacco fields, their masters vying for first choice of the crop. A buyer who waited last year for cured leaf has this year paid for it while it hangs green in the sheds.\\n\\nThe growers are extending their barns with the proceeds. Our own tobacconists, who twist the leaf into ropes for sale in the towns, have taken to buying back odd bundles from the sailors at the water's edge."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tobacco",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_ev_cd_tobacco }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.206 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 476,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "烟草局势可见",
              "en": "tobacco situation visible"
            },
            {
              "zh": "烟草结局尚未确定",
              "en": "tobacco outcome unsettled"
            },
            {
              "zh": "烟草事件冷却未生效",
              "en": "tobacco event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.206 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.206.title\n    desc = sol_obs_gen.206.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tobacco = yes\n        NOT = { has_variable = sol_obs_outcome_tobacco }\n        NOT = { has_variable = sol_obs_seen_tobacco_6 }\n        any_owned_location = { raw_material ?= goods:tobacco }\n        has_global_variable = sol_obs_world_hot_countries_tobacco\n        global_var:sol_obs_world_hot_countries_tobacco >= 3\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n        set_variable = sol_obs_seen_tobacco_6\n    }\n    option = {\n        name = sol_obs_gen.206.a\n        change_gold_effect = { scale = 2 }\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n    }\n    option = {\n        name = sol_obs_gen.206.b\n        sol_obs_change_stance_tobacco = { value = 15 }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.206.a\n    change_gold_effect = { scale = 2 }\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n}",
          "name": {
            "key": "sol_obs_gen.206.a",
            "raw_zh": "趁机多收一笔税款。",
            "zh": "趁机多收一笔税款。",
            "raw_en": "Take our share in taxes.",
            "en": "Take our share in taxes."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 2 }",
              "value": "2",
              "amount": "2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +2",
                "en": "Gold scale +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.1",
                "en": "add estate satisfaction · burghers estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.206.b\n    sol_obs_change_stance_tobacco = { value = 15 }\n}",
          "name": {
            "key": "sol_obs_gen.206.b",
            "raw_zh": "引导更多货源转向国内销售。",
            "zh": "引导更多货源转向国内销售。",
            "raw_en": "Keep more of the supply for the home market.",
            "en": "Keep more of the supply for the home market."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tobacco",
              "raw": "sol_obs_change_stance_tobacco = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 15",
                "en": "Increase tobacco [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TOBACCO_GLOBAL",
                "raw_zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "烟草局势可见",
          "en": "tobacco situation visible"
        },
        {
          "zh": "烟草结局尚未确定",
          "en": "tobacco outcome unsettled"
        },
        {
          "zh": "烟草事件 6未处于已见状态",
          "en": "tobacco event 6 not marked seen"
        },
        {
          "zh": "存在自有地点 (原料 ?= 烟草)",
          "en": "any owned location (raw material ?= goods:tobacco)"
        },
        {
          "zh": "存在 烟草全球热潮国家数",
          "en": "Present · tobacco hot countries"
        },
        {
          "zh": "烟草全球热潮国家数 >= 3",
          "en": "tobacco hot countries >= 3"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tobacco = yes",
            "en": "set variable sol_obs_ev_cd_tobacco = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tobacco_6",
          "value": "sol_obs_seen_tobacco_6",
          "amount": "sol_obs_seen_tobacco_6",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tobacco_6",
            "en": "set variable sol_obs_seen_tobacco_6"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_seen_tobacco_6 }\n    any_owned_location = { raw_material ?= goods:tobacco }\n    has_global_variable = sol_obs_world_hot_countries_tobacco\n    global_var:sol_obs_world_hot_countries_tobacco >= 3\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n    set_variable = sol_obs_seen_tobacco_6\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 996
    },
    {
      "id": "sol_obs_gen.207",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_gen.207.title",
        "raw_zh": "兴起的烟馆",
        "zh": "兴起的烟馆",
        "raw_en": "Rise of the Smoking Parlors",
        "en": "Rise of the Smoking Parlors"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.207.desc",
            "raw_zh": "市集广场周围新开了几家烟馆，烟斗按小时出租。一个男孩守着炭炉，客人一招手，他就夹起一块烧红的木炭，穿过几排长凳去帮人点烟。屋里有时烟雾浓得连他的身影都看不清。\\n\\n等着拉货回去的车夫最喜欢来这里消磨时间。城里人只要在旁边坐一会儿，就能听说我们的部队正往哪里行进，连沿途每个村子征用了几辆马车来运火药都能打听到。",
            "zh": "市集广场周围新开了几家烟馆，烟斗按小时出租。一个男孩守着炭炉，客人一招手，他就夹起一块烧红的木炭，穿过几排长凳去帮人点烟。屋里有时烟雾浓得连他的身影都看不清。\\n\\n等着拉货回去的车夫最喜欢来这里消磨时间。城里人只要在旁边坐一会儿，就能听说我们的部队正往哪里行进，连沿途每个村子征用了几辆马车来运火药都能打听到。",
            "raw_en": "About the market square several houses now let out pipes by the hour. A boy tends the brazier and carries a live coal from bench to bench, scarcely visible at times through the blue haze that fills the rooms.\\n\\nCarters waiting for a return load have made these smoking parlors their own. From them the townsmen learn where our troops are marching, down to the number of wagons requisitioned in each village for the carriage of powder.",
            "en": "About the market square several houses now let out pipes by the hour. A boy tends the brazier and carries a live coal from bench to bench, scarcely visible at times through the blue haze that fills the rooms.\\n\\nCarters waiting for a return load have made these smoking parlors their own. From them the townsmen learn where our troops are marching, down to the number of wagons requisitioned in each village for the carriage of powder."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tobacco",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_ev_cd_tobacco }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.207 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 477,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "烟草局势可见",
              "en": "tobacco situation visible"
            },
            {
              "zh": "烟草结局尚未确定",
              "en": "tobacco outcome unsettled"
            },
            {
              "zh": "烟草事件冷却未生效",
              "en": "tobacco event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.207 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.207.title\n    desc = sol_obs_gen.207.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tobacco = yes\n        NOT = { has_variable = sol_obs_outcome_tobacco }\n        NOT = { has_variable = sol_obs_seen_tobacco_7 }\n        sol_obs_display_hot20_share_tobacco >= 0.20\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n        set_variable = sol_obs_seen_tobacco_7\n    }\n    option = {\n        name = sol_obs_gen.207.a\n        sol_obs_change_stance_tobacco = { value = 15 }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }\n    }\n    option = {\n        name = sol_obs_gen.207.b\n        change_gold_effect = { scale = 2 }\n        add_government_power = government_power_extreme_penalty\n    }\n    option = {\n        name = sol_obs_gen.207.c\n        add_stability = stability_mild_bonus\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.207.a\n    sol_obs_change_stance_tobacco = { value = 15 }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }\n}",
          "name": {
            "key": "sol_obs_gen.207.a",
            "raw_zh": "随他们去吧。",
            "zh": "随他们去吧。",
            "raw_en": "Let them be.",
            "en": "Let them be."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tobacco",
              "raw": "sol_obs_change_stance_tobacco = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 15",
                "en": "Increase tobacco [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TOBACCO_GLOBAL",
                "raw_zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 +5",
                "en": "change societal value · traditionalist vs innovative +5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.207.b\n    change_gold_effect = { scale = 2 }\n    add_government_power = government_power_extreme_penalty\n}",
          "name": {
            "key": "sol_obs_gen.207.b",
            "raw_zh": "颁发营业许可，顺便收点费用。",
            "zh": "颁发营业许可，顺便收点费用。",
            "raw_en": "Issue licenses and collect the fees.",
            "en": "Issue licenses and collect the fees."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 2 }",
              "value": "2",
              "amount": "2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +2",
                "en": "Gold scale +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_government_power",
              "raw": "add_government_power = government_power_extreme_penalty",
              "value": "government_power_extreme_penalty",
              "amount": "-10",
              "target": "",
              "summary": {
                "zh": "政府力量 -10",
                "en": "add government power -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.207.c\n    add_stability = stability_mild_bonus\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }\n}",
          "name": {
            "key": "sol_obs_gen.207.c",
            "raw_zh": "把这些聚众闲聊的场所管起来。",
            "zh": "把这些聚众闲聊的场所管起来。",
            "raw_en": "Crack down on these noisy gatherings.",
            "en": "Crack down on these noisy gatherings."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_stability",
              "raw": "add_stability = stability_mild_bonus",
              "value": "stability_mild_bonus",
              "amount": "7",
              "target": "",
              "summary": {
                "zh": "稳定度 +7",
                "en": "add stability +7"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.1",
                "en": "add estate satisfaction · burghers estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 -5",
                "en": "change societal value · traditionalist vs innovative -5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "烟草局势可见",
          "en": "tobacco situation visible"
        },
        {
          "zh": "烟草结局尚未确定",
          "en": "tobacco outcome unsettled"
        },
        {
          "zh": "烟草事件 7未处于已见状态",
          "en": "tobacco event 7 not marked seen"
        },
        {
          "zh": "烟草热度 ≥20 占比 >= 20%",
          "en": "tobacco share at heat ≥20 >= 20%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tobacco = yes",
            "en": "set variable sol_obs_ev_cd_tobacco = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tobacco_7",
          "value": "sol_obs_seen_tobacco_7",
          "amount": "sol_obs_seen_tobacco_7",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tobacco_7",
            "en": "set variable sol_obs_seen_tobacco_7"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_seen_tobacco_7 }\n    sol_obs_display_hot20_share_tobacco >= 0.20\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n    set_variable = sol_obs_seen_tobacco_7\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 1030
    },
    {
      "id": "sol_obs_gen.208",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_gen.208.title",
        "raw_zh": "道德批评",
        "zh": "道德批评",
        "raw_en": "Moral Criticism",
        "en": "Moral Criticism"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.208.desc",
            "raw_zh": "发放救济的那天，一位传教士把散落在救济院台阶上的碎烟斗捡了起来。他把这些碎片高高举过头顶，当着大家的面算了算，从上次来这里到现在，他们花在烟草上的钱原本能买多少个面包。\\n\\n这番话传到隔壁街上，做陶烟斗的工匠们都很生气。多年来，救济院一直把收养的孤儿送到这条街上当学徒。跟救济院签学徒合同的，正是这些教孩子们做烟斗的陶工。",
            "zh": "发放救济的那天，一位传教士把散落在救济院台阶上的碎烟斗捡了起来。他把这些碎片高高举过头顶，当着大家的面算了算，从上次来这里到现在，他们花在烟草上的钱原本能买多少个面包。\\n\\n这番话传到隔壁街上，做陶烟斗的工匠们都很生气。多年来，救济院一直把收养的孤儿送到这条街上当学徒。跟救济院签学徒合同的，正是这些教孩子们做烟斗的陶工。",
            "raw_en": "On the day appointed for alms a preacher gathered up the broken pipes littering the steps of the poorhouse. Holding them aloft, he reckoned aloud how many loaves of bread had gone up in smoke since his last visit.\\n\\nThe sermon has deeply offended the makers of clay pipes in a neighbouring street. The poorhouse itself has long been in the habit of binding out its orphans to the master potters of that very street.",
            "en": "On the day appointed for alms a preacher gathered up the broken pipes littering the steps of the poorhouse. Holding them aloft, he reckoned aloud how many loaves of bread had gone up in smoke since his last visit.\\n\\nThe sermon has deeply offended the makers of clay pipes in a neighbouring street. The poorhouse itself has long been in the habit of binding out its orphans to the master potters of that very street."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tobacco",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_ev_cd_tobacco }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.208 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 478,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "烟草局势可见",
              "en": "tobacco situation visible"
            },
            {
              "zh": "烟草结局尚未确定",
              "en": "tobacco outcome unsettled"
            },
            {
              "zh": "烟草事件冷却未生效",
              "en": "tobacco event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.208 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.208.title\n    desc = sol_obs_gen.208.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tobacco = yes\n        NOT = { has_variable = sol_obs_outcome_tobacco }\n        NOT = { has_variable = sol_obs_seen_tobacco_8 }\n        sol_obs_display_hot20_share_tobacco >= 0.30\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }\n        set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n        set_variable = sol_obs_seen_tobacco_8\n    }\n    option = {\n        name = sol_obs_gen.208.a\n        add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_bonus }\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n        change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_left }\n    }\n    option = {\n        name = sol_obs_gen.208.b\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n        add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }\n        change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_right }\n    }\n    option = {\n        name = sol_obs_gen.208.c\n        sol_obs_change_stance_tobacco = { value = -15 }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.208.a\n    add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_bonus }\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n    change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_left }\n}",
          "name": {
            "key": "sol_obs_gen.208.a",
            "raw_zh": "布道者说得有道理。",
            "zh": "布道者说得有道理。",
            "raw_en": "The preachers have a point.",
            "en": "The preachers have a point."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_bonus }",
              "value": "estate_satisfaction_mild_bonus",
              "amount": "0.1",
              "target": "clergy_estate",
              "summary": {
                "zh": "阶层满意度 · 教士 +0.1",
                "en": "add estate satisfaction · clergy estate +0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.1",
                "en": "add estate satisfaction · burghers estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_left }",
              "value": "societal_value_minor_move_to_left",
              "amount": "-5",
              "target": "spiritualist_vs_humanist",
              "summary": {
                "zh": "社会价值观 · 宗教 ↔ 人文 -5",
                "en": "change societal value · spiritualist vs humanist -5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.208.b\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n    add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }\n    change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_right }\n}",
          "name": {
            "key": "sol_obs_gen.208.b",
            "raw_zh": "这只是正当生意，没什么可指责的。",
            "zh": "这只是正当生意，没什么可指责的。",
            "raw_en": "It is an honest trade; leave them alone.",
            "en": "It is an honest trade; leave them alone."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }",
              "value": "estate_satisfaction_mild_bonus",
              "amount": "0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 +0.1",
                "en": "add estate satisfaction · burghers estate +0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "clergy_estate",
              "summary": {
                "zh": "阶层满意度 · 教士 -0.1",
                "en": "add estate satisfaction · clergy estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = spiritualist_vs_humanist value = societal_value_minor_move_to_right }",
              "value": "societal_value_minor_move_to_right",
              "amount": "5",
              "target": "spiritualist_vs_humanist",
              "summary": {
                "zh": "社会价值观 · 宗教 ↔ 人文 +5",
                "en": "change societal value · spiritualist vs humanist +5"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.208.c\n    sol_obs_change_stance_tobacco = { value = -15 }\n}",
          "name": {
            "key": "sol_obs_gen.208.c",
            "raw_zh": "借这个机会给这股风潮降降温。",
            "zh": "借这个机会给这股风潮降降温。",
            "raw_en": "Use the outcry to cool the craze.",
            "en": "Use the outcry to cool the craze."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tobacco",
              "raw": "sol_obs_change_stance_tobacco = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 15",
                "en": "Decrease tobacco [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TOBACCO_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "烟草局势可见",
          "en": "tobacco situation visible"
        },
        {
          "zh": "烟草结局尚未确定",
          "en": "tobacco outcome unsettled"
        },
        {
          "zh": "烟草事件 8未处于已见状态",
          "en": "tobacco event 8 not marked seen"
        },
        {
          "zh": "烟草热度 ≥20 占比 >= 30%",
          "en": "tobacco share at heat ≥20 >= 30%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 教士",
            "en": "event illustration estate effect · clergy estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tobacco = yes",
            "en": "set variable sol_obs_ev_cd_tobacco = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tobacco_8",
          "value": "sol_obs_seen_tobacco_8",
          "amount": "sol_obs_seen_tobacco_8",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tobacco_8",
            "en": "set variable sol_obs_seen_tobacco_8"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_seen_tobacco_8 }\n    sol_obs_display_hot20_share_tobacco >= 0.30\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:clergy_estate background = estate_type:clergy_estate }\n    set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n    set_variable = sol_obs_seen_tobacco_8\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 1069
    },
    {
      "id": "sol_obs_gen.209",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_gen.209.title",
        "raw_zh": "管制下的走私",
        "zh": "管制下的走私",
        "raw_en": "Smuggling Under Restrictions",
        "en": "Smuggling Under Restrictions"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.209.desc",
            "raw_zh": "烟草管制让旧衣商做起了一笔好生意。从乡下送来的外套重得出奇，拆开衬里，从衣领到下摆，每个夹层里都塞满了上好的烟丝。熟练的裁缝只用一个小时就能取出烟丝，把衣服重新缝好。\\n\\n负责检查这个街区的官员最近穿上了一件做工精细的厚斗篷。裁缝作证说，他们每季都得送上这样一件衣服。送过之后，运旧衣的车整个季度都能顺利通过城门。",
            "zh": "烟草管制让旧衣商做起了一笔好生意。从乡下送来的外套重得出奇，拆开衬里，从衣领到下摆，每个夹层里都塞满了上好的烟丝。熟练的裁缝只用一个小时就能取出烟丝，把衣服重新缝好。\\n\\n负责检查这个街区的官员最近穿上了一件做工精细的厚斗篷。裁缝作证说，他们每季都得送上这样一件衣服。送过之后，运旧衣的车整个季度都能顺利通过城门。",
            "raw_en": "Our restrictions on tobacco have proved a boon to the secondhand clothes dealers. Coats of astonishing weight come in from the country, their linings quilted from collar to hem with the finest cut leaf. A tailor can empty and resew a coat in an hour.\\n\\nThe inspector of the district has lately acquired a fine new winter cloak. According to the tailor's testimony it was the customary payment for a full season's passage through the gates.",
            "en": "Our restrictions on tobacco have proved a boon to the secondhand clothes dealers. Coats of astonishing weight come in from the country, their linings quilted from collar to hem with the finest cut leaf. A tailor can empty and resew a coat in an hour.\\n\\nThe inspector of the district has lately acquired a fine new winter cloak. According to the tailor's testimony it was the customary payment for a full season's passage through the gates."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tobacco",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_ev_cd_tobacco }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.209 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 479,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "烟草局势可见",
              "en": "tobacco situation visible"
            },
            {
              "zh": "烟草结局尚未确定",
              "en": "tobacco outcome unsettled"
            },
            {
              "zh": "烟草事件冷却未生效",
              "en": "tobacco event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.209 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.209.title\n    desc = sol_obs_gen.209.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tobacco = yes\n        NOT = { has_variable = sol_obs_outcome_tobacco }\n        NOT = { has_variable = sol_obs_seen_tobacco_9 }\n        sol_obs_display_policy_tobacco = -1\n        sol_obs_display_hot20_share_tobacco >= 0.15\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n        set_variable = { name = sol_obs_seen_tobacco_9 value = yes years = 15 }\n    }\n    option = {\n        name = sol_obs_gen.209.a\n        sol_obs_switch_policy_ignore_tobacco = yes\n        add_government_power = government_power_extreme_penalty\n    }\n    option = {\n        name = sol_obs_gen.209.b\n        sol_obs_change_stance_tobacco = { value = -15 }\n        add_stability = stability_mild_penalty\n    }\n    option = {\n        name = sol_obs_gen.209.c\n        change_gold_effect = { scale = 2 }\n        add_prestige = prestige_mild_penalty\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.209.a\n    sol_obs_switch_policy_ignore_tobacco = yes\n    add_government_power = government_power_extreme_penalty\n}",
          "name": {
            "key": "sol_obs_gen.209.a",
            "raw_zh": "既然管不住，干脆取消限制吧。",
            "zh": "既然管不住，干脆取消限制吧。",
            "raw_en": "If it cannot be enforced, lift the restrictions.",
            "en": "If it cannot be enforced, lift the restrictions."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_switch_policy_ignore_tobacco",
              "raw": "sol_obs_switch_policy_ignore_tobacco = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "烟草[sol_obs_policy|e]免费切换为「忽视」",
                "en": "Switch tobacco [sol_obs_policy|e] to Ignore for free"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "remove_country_modifier",
                  "key": "sol_obs_tobacco_restrict_mod",
                  "duration": {},
                  "guards": [
                    "limit = {\n    has_country_modifier = sol_obs_tobacco_restrict_mod\n}"
                  ],
                  "via": "sol_obs_clear_policy_tobacco"
                },
                {
                  "action": "remove_country_modifier",
                  "key": "sol_obs_tobacco_promote_mod",
                  "duration": {},
                  "guards": [
                    "limit = {\n    has_country_modifier = sol_obs_tobacco_promote_mod\n}"
                  ],
                  "via": "sol_obs_clear_policy_tobacco"
                }
              ],
              "scripts": [
                "sol_obs_switch_policy_ignore_tobacco",
                "sol_obs_clear_policy_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_SWITCH_POLICY_IGNORE_TOBACCO_GLOBAL",
                "raw_zh": "烟草[sol_obs_policy|e]免费切换为「忽视」",
                "zh": "烟草[sol_obs_policy|e]免费切换为「忽视」",
                "raw_en": "Switch tobacco [sol_obs_policy|e] to Ignore for free",
                "en": "Switch tobacco [sol_obs_policy|e] to Ignore for free"
              }
            },
            {
              "action": "add_government_power",
              "raw": "add_government_power = government_power_extreme_penalty",
              "value": "government_power_extreme_penalty",
              "amount": "-10",
              "target": "",
              "summary": {
                "zh": "政府力量 -10",
                "en": "add government power -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.209.b\n    sol_obs_change_stance_tobacco = { value = -15 }\n    add_stability = stability_mild_penalty\n}",
          "name": {
            "key": "sol_obs_gen.209.b",
            "raw_zh": "严厉打击走私，绝不姑息！",
            "zh": "严厉打击走私，绝不姑息！",
            "raw_en": "Enforce the ban to the letter!",
            "en": "Enforce the ban to the letter!"
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "sol_obs_change_stance_tobacco",
              "raw": "sol_obs_change_stance_tobacco = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 15",
                "en": "Decrease tobacco [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tobacco"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TOBACCO_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，烟草[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tobacco [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "add_stability",
              "raw": "add_stability = stability_mild_penalty",
              "value": "stability_mild_penalty",
              "amount": "-7",
              "target": "",
              "summary": {
                "zh": "稳定度 -7",
                "en": "add stability -7"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_gen.209.c\n    change_gold_effect = { scale = 2 }\n    add_prestige = prestige_mild_penalty\n}",
          "name": {
            "key": "sol_obs_gen.209.c",
            "raw_zh": "只要国库也能分到一杯羹，就先睁一只眼闭一只眼吧。",
            "zh": "只要国库也能分到一杯羹，就先睁一只眼闭一只眼吧。",
            "raw_en": "As long as the treasury gets its cut, look the other way.",
            "en": "As long as the treasury gets its cut, look the other way."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 2 }",
              "value": "2",
              "amount": "2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +2",
                "en": "Gold scale +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_prestige",
              "raw": "add_prestige = prestige_mild_penalty",
              "value": "prestige_mild_penalty",
              "amount": "-10",
              "target": "",
              "summary": {
                "zh": "威望 -10",
                "en": "add prestige -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "烟草局势可见",
          "en": "tobacco situation visible"
        },
        {
          "zh": "烟草结局尚未确定",
          "en": "tobacco outcome unsettled"
        },
        {
          "zh": "烟草事件 9未处于已见状态",
          "en": "tobacco event 9 not marked seen"
        },
        {
          "zh": "烟草政策 = -1",
          "en": "tobacco policy = -1"
        },
        {
          "zh": "烟草热度 ≥20 占比 >= 15%",
          "en": "tobacco share at heat ≥20 >= 15%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tobacco = yes",
            "en": "set variable sol_obs_ev_cd_tobacco = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_seen_tobacco_9 value = yes years = 15 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tobacco_9 = yes",
            "en": "set variable sol_obs_seen_tobacco_9 = yes"
          },
          "context": [],
          "duration": {
            "years": "15"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_seen_tobacco_9 }\n    sol_obs_display_policy_tobacco = -1\n    sol_obs_display_hot20_share_tobacco >= 0.15\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n    set_variable = { name = sol_obs_seen_tobacco_9 value = yes years = 15 }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 1108
    },
    {
      "id": "sol_obs_gen.210",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_gen.210.title",
        "raw_zh": "街头流传的歌谣",
        "zh": "街头流传的歌谣",
        "raw_en": "Popular Verses and Songs",
        "en": "Popular Verses and Songs"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.210.desc",
            "raw_zh": "一首赞美烟草的歌从酒馆传到了城里的作坊。歌里的士兵说，行军路上，他先丢了钱袋，接着穿破了靴子，后来连心上人也离开了他。走了这么远，只有那支烟斗还一直陪着他。\\n\\n印刷商在歌词旁边画了个穿着漂亮军装的士兵，偏偏给他配了一张无赖的脸。歌词每重印一次就多出一段。出售这些歌页的店铺前，老兵们围在一起，为了最新那段到底是谁写的争得面红耳赤。",
            "zh": "一首赞美烟草的歌从酒馆传到了城里的作坊。歌里的士兵说，行军路上，他先丢了钱袋，接着穿破了靴子，后来连心上人也离开了他。走了这么远，只有那支烟斗还一直陪着他。\\n\\n印刷商在歌词旁边画了个穿着漂亮军装的士兵，偏偏给他配了一张无赖的脸。歌词每重印一次就多出一段。出售这些歌页的店铺前，老兵们围在一起，为了最新那段到底是谁写的争得面红耳赤。",
            "raw_en": "A ballad in praise of tobacco has travelled from the taverns to the workshops of our towns. A soldier tells how his pipe kept him company on the march long after his purse, his boots and his sweetheart had forsaken him.\\n\\nThe printers have given the soldier a handsome uniform and a most disreputable face. Each new impression carries a fresh verse, and veterans gathering about the stalls can be heard hotly disputing its authorship.",
            "en": "A ballad in praise of tobacco has travelled from the taverns to the workshops of our towns. A soldier tells how his pipe kept him company on the march long after his purse, his boots and his sweetheart had forsaken him.\\n\\nThe printers have given the soldier a handsome uniform and a most disreputable face. Each new impression carries a fresh verse, and veterans gathering about the stalls can be heard hotly disputing its authorship."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tobacco",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_ev_cd_tobacco }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.210 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 480,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "烟草局势可见",
              "en": "tobacco situation visible"
            },
            {
              "zh": "烟草结局尚未确定",
              "en": "tobacco outcome unsettled"
            },
            {
              "zh": "烟草事件冷却未生效",
              "en": "tobacco event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.210 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.210.title\n    desc = sol_obs_gen.210.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tobacco = yes\n        NOT = { has_variable = sol_obs_outcome_tobacco }\n        NOT = { has_variable = sol_obs_seen_tobacco_10 }\n        sol_obs_display_hot45_share_tobacco >= 0.20\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n        set_variable = sol_obs_seen_tobacco_10\n    }\n    option = {\n        name = sol_obs_gen.210.a\n        add_prestige = prestige_mild_bonus\n        add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.210.a\n    add_prestige = prestige_mild_bonus\n    add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }\n}",
          "name": {
            "key": "sol_obs_gen.210.a",
            "raw_zh": "挺有意思的，随他们唱去吧。",
            "zh": "挺有意思的，随他们唱去吧。",
            "raw_en": "Catchy enough—let them sing.",
            "en": "Catchy enough—let them sing."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_prestige",
              "raw": "add_prestige = prestige_mild_bonus",
              "value": "prestige_mild_bonus",
              "amount": "10",
              "target": "",
              "summary": {
                "zh": "威望 +10",
                "en": "add prestige +10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:clergy_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "clergy_estate",
              "summary": {
                "zh": "阶层满意度 · 教士 -0.1",
                "en": "add estate satisfaction · clergy estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "烟草局势可见",
          "en": "tobacco situation visible"
        },
        {
          "zh": "烟草结局尚未确定",
          "en": "tobacco outcome unsettled"
        },
        {
          "zh": "烟草事件 10未处于已见状态",
          "en": "tobacco event 10 not marked seen"
        },
        {
          "zh": "烟草热度 ≥45 占比 >= 20%",
          "en": "tobacco share at heat ≥45 >= 20%"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tobacco = yes",
            "en": "set variable sol_obs_ev_cd_tobacco = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = sol_obs_seen_tobacco_10",
          "value": "sol_obs_seen_tobacco_10",
          "amount": "sol_obs_seen_tobacco_10",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tobacco_10",
            "en": "set variable sol_obs_seen_tobacco_10"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_seen_tobacco_10 }\n    sol_obs_display_hot45_share_tobacco >= 0.20\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n    set_variable = sol_obs_seen_tobacco_10\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 1147
    },
    {
      "id": "sol_obs_gen.211",
      "namespace": "sol_obs_gen",
      "category": "generic",
      "game_category": "situation_event",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_gen.211.title",
        "raw_zh": "商人联合进货",
        "zh": "商人联合进货",
        "raw_en": "Merchants Pool Their Orders",
        "en": "Merchants Pool Their Orders"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_gen.211.desc",
            "raw_zh": "[target_market.GetName]最大的酒馆门外贴出了一张告示，请烟草商在柜台后面的簿子上登记。老板挨个问他们一个月能卖掉多少烟叶，再把估计的重量写在每个人的名字旁边。\\n\\n单看每一笔，谁都要不了多少货。把整页的数字加起来，就有批发商愿意定期送货了。他雇的切烟工已经在马厩前的院子里架好了工作台，正磨着长刀，等第一批烟叶送到。",
            "zh": "[target_market.GetName]最大的酒馆门外贴出了一张告示，请烟草商在柜台后面的簿子上登记。老板挨个问他们一个月能卖掉多少烟叶，再把估计的重量写在每个人的名字旁边。\\n\\n单看每一笔，谁都要不了多少货。把整页的数字加起来，就有批发商愿意定期送货了。他雇的切烟工已经在马厩前的院子里架好了工作台，正磨着长刀，等第一批烟叶送到。",
            "raw_en": "Outside the largest tavern in [target_market.GetName] a notice invites tobacco dealers to enter their names in a book behind the bar. Beside each name the host sets down the weight of leaf the subscriber expects to sell in a month.\\n\\nSmall as these entries are, together they have secured the services of a wholesale merchant. His cutter has set up a bench in the stable yard and is sharpening the long blade for the first delivery.",
            "en": "Outside the largest tavern in [target_market.GetName] a notice invites tobacco dealers to enter their names in a book behind the bar. Beside each name the host sets down the weight of leaf the subscriber expects to sell in a month.\\n\\nSmall as these entries are, together they have secured the services of a wholesale merchant. His cutter has set up a bench in the stable yard and is sharpening the long blade for the first delivery."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "situations",
          "chain": [
            "sol_obs_tobacco",
            "on_monthly"
          ],
          "guards": [
            "limit = {\n    is_human = yes\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_ev_cd_tobacco }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_gen.211 days = 1 }",
          "source_file": "src/stable/in_game/common/situations/SOL_obs_situations.txt",
          "line_number": 481,
          "conditions": [
            {
              "zh": "玩家国家",
              "en": "is human"
            },
            {
              "zh": "烟草局势可见",
              "en": "tobacco situation visible"
            },
            {
              "zh": "烟草结局尚未确定",
              "en": "tobacco outcome unsettled"
            },
            {
              "zh": "烟草事件冷却未生效",
              "en": "tobacco event cooldown inactive"
            }
          ],
          "weight": "10",
          "total_weight": 370
        }
      ],
      "raw": "sol_obs_gen.211 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_gen.211.title\n    desc = sol_obs_gen.211.desc\n    outcome = neutral\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        sol_obs_country_visible_tobacco = yes\n        NOT = { has_variable = sol_obs_outcome_tobacco }\n        NOT = { has_variable = sol_obs_seen_tobacco_11 }\n        any_owned_location = { is_market_center = yes }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n        set_variable = { name = sol_obs_seen_tobacco_11 value = yes years = 10 }\n        random_owned_location = {\n            limit = { is_market_center = yes exists = market }\n            market = { save_scope_as = target_market }\n        }\n    }\n    option = {\n        name = sol_obs_gen.211.a\n        if = {\n            limit = {\n                exists = scope:target_market\n            }\n            scope:target_market = {\n                add_temporary_demand = {\n                    type = demand:sol_obs_tobacco_market_surge\n                    years = 10\n                }\n            }\n        }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_gen.211.a\n    if = {\n        limit = {\n            exists = scope:target_market\n        }\n        scope:target_market = {\n            add_temporary_demand = {\n                type = demand:sol_obs_tobacco_market_surge\n                years = 10\n            }\n        }\n    }\n}",
          "name": {
            "key": "sol_obs_gen.211.a",
            "raw_zh": "好吧，这会推高当地的需求。",
            "zh": "好吧，这会推高当地的需求。",
            "raw_en": "Very well—that will keep demand high.",
            "en": "Very well—that will keep demand high."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_temporary_demand",
              "raw": "add_temporary_demand = {\n    type = demand:sol_obs_tobacco_market_surge\n    years = 10\n}",
              "value": "",
              "amount": "",
              "target": "sol_obs_tobacco_market_surge",
              "summary": {
                "zh": "临时市场需求",
                "en": "add temporary demand"
              },
              "context": [
                {
                  "zh": "若 (存在 = scope:target_market)",
                  "en": "if (exists = scope:target market)"
                },
                {
                  "zh": "scope:target_market",
                  "en": "scope:target market"
                }
              ],
              "duration": {
                "years": "10"
              },
              "refs": [
                {
                  "action": "add_temporary_demand",
                  "key": "sol_obs_tobacco_market_surge",
                  "duration": {
                    "years": "10"
                  },
                  "guards": []
                }
              ],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "烟草局势可见",
          "en": "tobacco situation visible"
        },
        {
          "zh": "烟草结局尚未确定",
          "en": "tobacco outcome unsettled"
        },
        {
          "zh": "烟草事件 11未处于已见状态",
          "en": "tobacco event 11 not marked seen"
        },
        {
          "zh": "存在自有地点 (市场中心)",
          "en": "any owned location (is market center)"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_ev_cd_tobacco = yes",
            "en": "set variable sol_obs_ev_cd_tobacco = yes"
          },
          "context": [],
          "duration": {
            "months": "18"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_seen_tobacco_11 value = yes years = 10 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_seen_tobacco_11 = yes",
            "en": "set variable sol_obs_seen_tobacco_11 = yes"
          },
          "context": [],
          "duration": {
            "years": "10"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "save_scope_as",
          "raw": "save_scope_as = target_market",
          "value": "target_market",
          "amount": "target_market",
          "target": "",
          "summary": {
            "zh": "保存目标 target_market",
            "en": "save scope as target_market"
          },
          "context": [
            {
              "zh": "随机自有地点 (市场中心 且 存在 = 市场)",
              "en": "random owned location (is market center and exists = market)"
            },
            {
              "zh": "市场",
              "en": "market"
            }
          ],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    sol_obs_country_visible_tobacco = yes\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n    NOT = { has_variable = sol_obs_seen_tobacco_11 }\n    any_owned_location = { is_market_center = yes }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_ev_cd_tobacco value = yes months = 18 }\n    set_variable = { name = sol_obs_seen_tobacco_11 value = yes years = 10 }\n    random_owned_location = {\n        limit = { is_market_center = yes exists = market }\n        market = { save_scope_as = target_market }\n    }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_generic_events.txt",
      "line_number": 1175
    },
    {
      "id": "sol_obs_legacy.1",
      "namespace": "sol_obs_legacy",
      "category": "legacy",
      "game_category": "",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_legacy.1.title",
        "raw_zh": "咖啡馆里的讨论",
        "zh": "咖啡馆里的讨论",
        "raw_en": "Coffeehouse Discussions",
        "en": "Coffeehouse Discussions"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_legacy.1.desc",
            "raw_zh": "给城里的商人寄信，在信封上写他常去的咖啡馆，往往比写他的住址更可靠。店主知道每位常客喜欢坐哪张桌子，连他们大概几点钟会推门进来都能猜得很准。\\n\\n昨天，有人在咖啡桌旁大声读了一封从远方港口寄来的信。一艘大家早以为已经沉没的商船平安进了港。杯里的咖啡还没凉，船上的货就有了买主，还有好几个人愿意出钱合伙跑下一趟。",
            "zh": "给城里的商人寄信，在信封上写他常去的咖啡馆，往往比写他的住址更可靠。店主知道每位常客喜欢坐哪张桌子，连他们大概几点钟会推门进来都能猜得很准。\\n\\n昨天，有人在咖啡桌旁大声读了一封从远方港口寄来的信。一艘大家早以为已经沉没的商船平安进了港。杯里的咖啡还没凉，船上的货就有了买主，还有好几个人愿意出钱合伙跑下一趟。",
            "raw_en": "A letter addressed to a merchant at his accustomed coffeehouse reaches him more surely than one sent to his lodgings. The keeper knows his table and can predict his arrival almost to the hour.\\n\\nYesterday a letter from a distant port was read aloud at one such table. Before the coffee had gone cold a ship long given up for lost had found a buyer for her cargo and several new partners for her next voyage.",
            "en": "A letter addressed to a merchant at his accustomed coffeehouse reaches him more surely than one sent to his lodgings. The keeper knows his table and can predict his arrival almost to the hour.\\n\\nYesterday a letter from a distant port was read aloud at one such table. Before the coffee had gone cold a ship long given up for lost had found a buyer for her cargo and several new partners for her next voyage."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "positive",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = happy\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "on_action",
          "chain": [
            "four_yearly_country_pulse",
            "sol_obs_legacy_pulse"
          ],
          "guards": [
            "trigger = {\n    is_human = yes\n}",
            "limit = {\n    has_variable = sol_obs_outcome_coffee\n    var:sol_obs_outcome_coffee = 1\n    NOT = { sol_obs_country_visible_coffee = yes }\n    NOT = { has_variable = sol_obs_legacy_cd_coffee }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_legacy.1 days = 1 }",
          "source_file": "src/stable/in_game/common/on_action/SOL_obs_legacy_on_actions.txt",
          "line_number": 20,
          "conditions": [
            {
              "zh": "存在 咖啡结局",
              "en": "Present · coffee outcome"
            },
            {
              "zh": "咖啡结局 = 痴迷",
              "en": "coffee outcome = Obsession"
            },
            {
              "zh": "非(咖啡局势可见)",
              "en": "not (coffee situation visible)"
            },
            {
              "zh": "咖啡传承冷却未生效",
              "en": "coffee legacy cooldown inactive"
            }
          ],
          "weight": "20",
          "total_weight": 100
        }
      ],
      "raw": "sol_obs_legacy.1 = {\n    type = country_event\n    title = sol_obs_legacy.1.title\n    desc = sol_obs_legacy.1.desc\n    outcome = positive\n    illustration_tags = {\n        10 = happy\n        10 = interior\n    }\n    trigger = {\n        has_variable = sol_obs_outcome_coffee\n        var:sol_obs_outcome_coffee = 1\n        NOT = { sol_obs_country_visible_coffee = yes }\n        NOT = { has_variable = sol_obs_legacy_cd_coffee }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_legacy_cd_coffee value = yes years = 20 }\n    }\n    option = {\n        name = sol_obs_legacy.1.a\n        add_prestige = prestige_mild_bonus\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_tiny_move_to_right }\n    }\n    option = {\n        name = sol_obs_legacy.1.b\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_legacy.1.a\n    add_prestige = prestige_mild_bonus\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_tiny_move_to_right }\n}",
          "name": {
            "key": "sol_obs_legacy.1.a",
            "raw_zh": "这正是我们国家充满活力的体现。",
            "zh": "这正是我们国家充满活力的体现。",
            "raw_en": "A sign of a lively country.",
            "en": "A sign of a lively country."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_prestige",
              "raw": "add_prestige = prestige_mild_bonus",
              "value": "prestige_mild_bonus",
              "amount": "10",
              "target": "",
              "summary": {
                "zh": "威望 +10",
                "en": "add prestige +10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_tiny_move_to_right }",
              "value": "societal_value_tiny_move_to_right",
              "amount": "2",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 +2",
                "en": "change societal value · traditionalist vs innovative +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_legacy.1.b\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n}",
          "name": {
            "key": "sol_obs_legacy.1.b",
            "raw_zh": "多给市民阶层一些支持。",
            "zh": "多给市民阶层一些支持。",
            "raw_en": "Show our support for the burghers.",
            "en": "Show our support for the burghers."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }",
              "value": "estate_satisfaction_mild_bonus",
              "amount": "0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 +0.1",
                "en": "add estate satisfaction · burghers estate +0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "存在 咖啡结局",
          "en": "Present · coffee outcome"
        },
        {
          "zh": "咖啡结局 = 痴迷",
          "en": "coffee outcome = Obsession"
        },
        {
          "zh": "非(咖啡局势可见)",
          "en": "not (coffee situation visible)"
        },
        {
          "zh": "咖啡传承冷却未生效",
          "en": "coffee legacy cooldown inactive"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_legacy_cd_coffee value = yes years = 20 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_legacy_cd_coffee = yes",
            "en": "set variable sol_obs_legacy_cd_coffee = yes"
          },
          "context": [],
          "duration": {
            "years": "20"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    has_variable = sol_obs_outcome_coffee\n    var:sol_obs_outcome_coffee = 1\n    NOT = { sol_obs_country_visible_coffee = yes }\n    NOT = { has_variable = sol_obs_legacy_cd_coffee }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_legacy_cd_coffee value = yes years = 20 }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_legacy_events.txt",
      "line_number": 4
    },
    {
      "id": "sol_obs_legacy.2",
      "namespace": "sol_obs_legacy",
      "category": "legacy",
      "game_category": "",
      "commodity": "coffee",
      "goods": [
        "coffee"
      ],
      "title": {
        "key": "sol_obs_legacy.2.title",
        "raw_zh": "咖啡馆里的政治讽刺",
        "zh": "咖啡馆里的政治讽刺",
        "raw_en": "Political Satire in the Coffeehouses",
        "en": "Political Satire in the Coffeehouses"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_legacy.2.desc",
            "raw_zh": "昨晚，咖啡馆里挤满了人。一位擅长讲笑话的常客试着把我们刚颁布的法令编成诗，偏偏找不到能和大臣的头衔押韵的词。屋子后面有人高声提了个建议，满屋的人都笑着站了起来。\\n\\n天刚亮，印着这首诗的传单就摆上了街头。小贩就站在大臣的窗下叫卖，法令正是从这里发出的。地方法官送来了一份印本。印刷商没在纸上留下自己的名字，倒是把大臣的印章印得和原件一模一样。",
            "zh": "昨晚，咖啡馆里挤满了人。一位擅长讲笑话的常客试着把我们刚颁布的法令编成诗，偏偏找不到能和大臣的头衔押韵的词。屋子后面有人高声提了个建议，满屋的人都笑着站了起来。\\n\\n天刚亮，印着这首诗的传单就摆上了街头。小贩就站在大臣的窗下叫卖，法令正是从这里发出的。地方法官送来了一份印本。印刷商没在纸上留下自己的名字，倒是把大臣的印章印得和原件一模一样。",
            "raw_en": "Last night a wit in a crowded coffeehouse undertook to explain our latest ordinance in verse. He struggled to find a rhyme for the minister's title until a suggestion from the back of the room brought the company to its feet.\\n\\nAt daybreak hawkers were selling the verses outside the very office from which the ordinance issued. The magistrate has sent us a copy. The printer has omitted his name, but faithfully reproduced the minister's seal.",
            "en": "Last night a wit in a crowded coffeehouse undertook to explain our latest ordinance in verse. He struggled to find a rhyme for the minister's title until a suggestion from the back of the room brought the company to its feet.\\n\\nAt daybreak hawkers were selling the verses outside the very office from which the ordinance issued. The magistrate has sent us a copy. The printer has omitted his name, but faithfully reproduced the minister's seal."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "negative",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = angry\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "on_action",
          "chain": [
            "four_yearly_country_pulse",
            "sol_obs_legacy_pulse"
          ],
          "guards": [
            "trigger = {\n    is_human = yes\n}",
            "limit = {\n    has_variable = sol_obs_outcome_coffee\n    var:sol_obs_outcome_coffee = 1\n    NOT = { sol_obs_country_visible_coffee = yes }\n    NOT = { has_variable = sol_obs_legacy_cd_coffee }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_legacy.2 days = 1 }",
          "source_file": "src/stable/in_game/common/on_action/SOL_obs_legacy_on_actions.txt",
          "line_number": 21,
          "conditions": [
            {
              "zh": "存在 咖啡结局",
              "en": "Present · coffee outcome"
            },
            {
              "zh": "咖啡结局 = 痴迷",
              "en": "coffee outcome = Obsession"
            },
            {
              "zh": "非(咖啡局势可见)",
              "en": "not (coffee situation visible)"
            },
            {
              "zh": "咖啡传承冷却未生效",
              "en": "coffee legacy cooldown inactive"
            }
          ],
          "weight": "20",
          "total_weight": 100
        }
      ],
      "raw": "sol_obs_legacy.2 = {\n    type = country_event\n    title = sol_obs_legacy.2.title\n    desc = sol_obs_legacy.2.desc\n    outcome = negative\n    illustration_tags = {\n        10 = angry\n        10 = interior\n    }\n    trigger = {\n        has_variable = sol_obs_outcome_coffee\n        var:sol_obs_outcome_coffee = 1\n        NOT = { sol_obs_country_visible_coffee = yes }\n        NOT = { has_variable = sol_obs_legacy_cd_coffee }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_legacy_cd_coffee value = yes years = 20 }\n    }\n    option = {\n        name = sol_obs_legacy.2.a\n        change_gold_effect = { scale = -2 }\n        if = {\n            limit = {\n                current_age_or_later = { age = age_5_absolutism }\n            }\n            change_societal_value = { type = absolutism_vs_liberalism value = societal_value_tiny_move_to_left }\n        }\n        else = {\n            change_societal_value = { type = traditionalist_vs_innovative value = societal_value_tiny_move_to_left }\n        }\n    }\n    option = {\n        name = sol_obs_legacy.2.b\n        add_government_power = government_power_extreme_penalty\n        if = {\n            limit = {\n                current_age_or_later = { age = age_5_absolutism }\n            }\n            change_societal_value = { type = absolutism_vs_liberalism value = societal_value_tiny_move_to_right }\n        }\n        else = {\n            change_societal_value = { type = spiritualist_vs_humanist value = societal_value_tiny_move_to_right }\n        }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_legacy.2.a\n    change_gold_effect = { scale = -2 }\n    if = {\n        limit = {\n            current_age_or_later = { age = age_5_absolutism }\n        }\n        change_societal_value = { type = absolutism_vs_liberalism value = societal_value_tiny_move_to_left }\n    }\n    else = {\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_tiny_move_to_left }\n    }\n}",
          "name": {
            "key": "sol_obs_legacy.2.a",
            "raw_zh": "花钱查出幕后黑手，把事情压下去。",
            "zh": "花钱查出幕后黑手，把事情压下去。",
            "raw_en": "Pay for discreet inquiries and shut it down.",
            "en": "Pay for discreet inquiries and shut it down."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = -2 }",
              "value": "-2",
              "amount": "-2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 -2",
                "en": "Gold scale -2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = absolutism_vs_liberalism value = societal_value_tiny_move_to_left }",
              "value": "societal_value_tiny_move_to_left",
              "amount": "-2",
              "target": "absolutism_vs_liberalism",
              "summary": {
                "zh": "社会价值观 · 专制 ↔ 自由 -2",
                "en": "change societal value · absolutism vs liberalism -2"
              },
              "context": [
                {
                  "zh": "若 (所处时代不早于 专制主义时代)",
                  "en": "if (current age or later age 5 absolutism)"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_tiny_move_to_left }",
              "value": "societal_value_tiny_move_to_left",
              "amount": "-2",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 -2",
                "en": "change societal value · traditionalist vs innovative -2"
              },
              "context": [
                {
                  "zh": "否则",
                  "en": "else"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_legacy.2.b\n    add_government_power = government_power_extreme_penalty\n    if = {\n        limit = {\n            current_age_or_later = { age = age_5_absolutism }\n        }\n        change_societal_value = { type = absolutism_vs_liberalism value = societal_value_tiny_move_to_right }\n    }\n    else = {\n        change_societal_value = { type = spiritualist_vs_humanist value = societal_value_tiny_move_to_right }\n    }\n}",
          "name": {
            "key": "sol_obs_legacy.2.b",
            "raw_zh": "算了吧，喝了咖啡的人嘴本来就停不下来。",
            "zh": "算了吧，喝了咖啡的人嘴本来就停不下来。",
            "raw_en": "Forget it—people never stop talking after coffee anyway.",
            "en": "Forget it—people never stop talking after coffee anyway."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_government_power",
              "raw": "add_government_power = government_power_extreme_penalty",
              "value": "government_power_extreme_penalty",
              "amount": "-10",
              "target": "",
              "summary": {
                "zh": "政府力量 -10",
                "en": "add government power -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = absolutism_vs_liberalism value = societal_value_tiny_move_to_right }",
              "value": "societal_value_tiny_move_to_right",
              "amount": "2",
              "target": "absolutism_vs_liberalism",
              "summary": {
                "zh": "社会价值观 · 专制 ↔ 自由 +2",
                "en": "change societal value · absolutism vs liberalism +2"
              },
              "context": [
                {
                  "zh": "若 (所处时代不早于 专制主义时代)",
                  "en": "if (current age or later age 5 absolutism)"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = spiritualist_vs_humanist value = societal_value_tiny_move_to_right }",
              "value": "societal_value_tiny_move_to_right",
              "amount": "2",
              "target": "spiritualist_vs_humanist",
              "summary": {
                "zh": "社会价值观 · 宗教 ↔ 人文 +2",
                "en": "change societal value · spiritualist vs humanist +2"
              },
              "context": [
                {
                  "zh": "否则",
                  "en": "else"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "存在 咖啡结局",
          "en": "Present · coffee outcome"
        },
        {
          "zh": "咖啡结局 = 痴迷",
          "en": "coffee outcome = Obsession"
        },
        {
          "zh": "非(咖啡局势可见)",
          "en": "not (coffee situation visible)"
        },
        {
          "zh": "咖啡传承冷却未生效",
          "en": "coffee legacy cooldown inactive"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_legacy_cd_coffee value = yes years = 20 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_legacy_cd_coffee = yes",
            "en": "set variable sol_obs_legacy_cd_coffee = yes"
          },
          "context": [],
          "duration": {
            "years": "20"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    has_variable = sol_obs_outcome_coffee\n    var:sol_obs_outcome_coffee = 1\n    NOT = { sol_obs_country_visible_coffee = yes }\n    NOT = { has_variable = sol_obs_legacy_cd_coffee }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_legacy_cd_coffee value = yes years = 20 }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_legacy_events.txt",
      "line_number": 34
    },
    {
      "id": "sol_obs_legacy.101",
      "namespace": "sol_obs_legacy",
      "category": "legacy",
      "game_category": "",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_legacy.101.title",
        "raw_zh": "饮茶礼仪",
        "zh": "饮茶礼仪",
        "raw_en": "The Custom of Serving Tea",
        "en": "The Custom of Serving Tea"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_legacy.101.desc",
            "raw_zh": "在我国贵族看来，主人还没给客人倒上第一杯茶就谈正事，很不礼貌。昨天，两位为遗产争执了多年的贵族在一位共同的朋友家见了面。两人都很讲究喝茶的礼节。\\n\\n一位在场的外国使节回来后，向秘书描述了当时的情形。将近一个小时里，两人把能想到的客套话全说了一遍。谁的茶杯里刚少了一口，另一位就立刻提起茶壶，替他把杯子加满。",
            "zh": "在我国贵族看来，主人还没给客人倒上第一杯茶就谈正事，很不礼貌。昨天，两位为遗产争执了多年的贵族在一位共同的朋友家见了面。两人都很讲究喝茶的礼节。\\n\\n一位在场的外国使节回来后，向秘书描述了当时的情形。将近一个小时里，两人把能想到的客套话全说了一遍。谁的茶杯里刚少了一口，另一位就立刻提起茶壶，替他把杯子加满。",
            "raw_en": "Among our nobility it is considered ill breeding to speak of business before the first serving of tea. Yesterday two noblemen long at odds over an inheritance observed this custom most scrupulously under the roof of a mutual friend.\\n\\nA foreign envoy present on the occasion has described the meeting to his secretary. For the better part of an hour the gentlemen exchanged every imaginable courtesy, each taking pains to keep the other's cup filled.",
            "en": "Among our nobility it is considered ill breeding to speak of business before the first serving of tea. Yesterday two noblemen long at odds over an inheritance observed this custom most scrupulously under the roof of a mutual friend.\\n\\nA foreign envoy present on the occasion has described the meeting to his secretary. For the better part of an hour the gentlemen exchanged every imaginable courtesy, each taking pains to keep the other's cup filled."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "positive",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = happy\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "on_action",
          "chain": [
            "four_yearly_country_pulse",
            "sol_obs_legacy_pulse"
          ],
          "guards": [
            "trigger = {\n    is_human = yes\n}",
            "limit = {\n    has_variable = sol_obs_outcome_tea\n    var:sol_obs_outcome_tea = 1\n    NOT = { sol_obs_country_visible_tea = yes }\n    NOT = { has_variable = sol_obs_legacy_cd_tea }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_legacy.101 days = 1 }",
          "source_file": "src/stable/in_game/common/on_action/SOL_obs_legacy_on_actions.txt",
          "line_number": 33,
          "conditions": [
            {
              "zh": "存在 茶结局",
              "en": "Present · tea outcome"
            },
            {
              "zh": "茶结局 = 痴迷",
              "en": "tea outcome = Obsession"
            },
            {
              "zh": "非(茶局势可见)",
              "en": "not (tea situation visible)"
            },
            {
              "zh": "茶传承冷却未生效",
              "en": "tea legacy cooldown inactive"
            }
          ],
          "weight": "20",
          "total_weight": 100
        }
      ],
      "raw": "sol_obs_legacy.101 = {\n    type = country_event\n    title = sol_obs_legacy.101.title\n    desc = sol_obs_legacy.101.desc\n    outcome = positive\n    illustration_tags = {\n        10 = happy\n        10 = interior\n    }\n    trigger = {\n        has_variable = sol_obs_outcome_tea\n        var:sol_obs_outcome_tea = 1\n        NOT = { sol_obs_country_visible_tea = yes }\n        NOT = { has_variable = sol_obs_legacy_cd_tea }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:nobles_estate background = estate_type:nobles_estate }\n        set_variable = { name = sol_obs_legacy_cd_tea value = yes years = 20 }\n    }\n    option = {\n        name = sol_obs_legacy.101.a\n        add_stability = stability_mild_bonus\n        change_societal_value = { type = individualism_vs_communalism value = societal_value_tiny_move_to_right }\n    }\n    option = {\n        name = sol_obs_legacy.101.b\n        add_prestige = prestige_mild_bonus\n        if = {\n            limit = {\n                current_age_or_later = { age = age_3_discovery }\n            }\n            change_societal_value = { type = outward_vs_inward value = societal_value_tiny_move_to_left }\n        }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_legacy.101.a\n    add_stability = stability_mild_bonus\n    change_societal_value = { type = individualism_vs_communalism value = societal_value_tiny_move_to_right }\n}",
          "name": {
            "key": "sol_obs_legacy.101.a",
            "raw_zh": "多喝点茶，大家火气都能小不少。",
            "zh": "多喝点茶，大家火气都能小不少。",
            "raw_en": "A cup of tea does calm people down.",
            "en": "A cup of tea does calm people down."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_stability",
              "raw": "add_stability = stability_mild_bonus",
              "value": "stability_mild_bonus",
              "amount": "7",
              "target": "",
              "summary": {
                "zh": "稳定度 +7",
                "en": "add stability +7"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = individualism_vs_communalism value = societal_value_tiny_move_to_right }",
              "value": "societal_value_tiny_move_to_right",
              "amount": "2",
              "target": "individualism_vs_communalism",
              "summary": {
                "zh": "社会价值观 · 个人 ↔ 集体 +2",
                "en": "change societal value · individualism vs communalism +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_legacy.101.b\n    add_prestige = prestige_mild_bonus\n    if = {\n        limit = {\n            current_age_or_later = { age = age_3_discovery }\n        }\n        change_societal_value = { type = outward_vs_inward value = societal_value_tiny_move_to_left }\n    }\n}",
          "name": {
            "key": "sol_obs_legacy.101.b",
            "raw_zh": "用我们的茶礼款待外国使节。",
            "zh": "用我们的茶礼款待外国使节。",
            "raw_en": "Receive foreign envoys with tea.",
            "en": "Receive foreign envoys with tea."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_prestige",
              "raw": "add_prestige = prestige_mild_bonus",
              "value": "prestige_mild_bonus",
              "amount": "10",
              "target": "",
              "summary": {
                "zh": "威望 +10",
                "en": "add prestige +10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = outward_vs_inward value = societal_value_tiny_move_to_left }",
              "value": "societal_value_tiny_move_to_left",
              "amount": "-2",
              "target": "outward_vs_inward",
              "summary": {
                "zh": "社会价值观 · 外向 ↔ 内向 -2",
                "en": "change societal value · outward vs inward -2"
              },
              "context": [
                {
                  "zh": "若 (所处时代不早于 地理大发现时代)",
                  "en": "if (current age or later age 3 discovery)"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "存在 茶结局",
          "en": "Present · tea outcome"
        },
        {
          "zh": "茶结局 = 痴迷",
          "en": "tea outcome = Obsession"
        },
        {
          "zh": "非(茶局势可见)",
          "en": "not (tea situation visible)"
        },
        {
          "zh": "茶传承冷却未生效",
          "en": "tea legacy cooldown inactive"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:nobles_estate background = estate_type:nobles_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 贵族",
            "en": "event illustration estate effect · nobles estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_legacy_cd_tea value = yes years = 20 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_legacy_cd_tea = yes",
            "en": "set variable sol_obs_legacy_cd_tea = yes"
          },
          "context": [],
          "duration": {
            "years": "20"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    has_variable = sol_obs_outcome_tea\n    var:sol_obs_outcome_tea = 1\n    NOT = { sol_obs_country_visible_tea = yes }\n    NOT = { has_variable = sol_obs_legacy_cd_tea }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:nobles_estate background = estate_type:nobles_estate }\n    set_variable = { name = sol_obs_legacy_cd_tea value = yes years = 20 }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_legacy_events.txt",
      "line_number": 81
    },
    {
      "id": "sol_obs_legacy.102",
      "namespace": "sol_obs_legacy",
      "category": "legacy",
      "game_category": "",
      "commodity": "tea",
      "goods": [
        "tea"
      ],
      "title": {
        "key": "sol_obs_legacy.102.title",
        "raw_zh": "居高不下的茶价",
        "zh": "居高不下的茶价",
        "raw_en": "High Tea Prices",
        "en": "High Tea Prices"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_legacy.102.desc",
            "raw_zh": "最近几批茶叶的价格涨了，连国内最偏远的村子也受到了影响。在每周一次的集市上，一枚铜币照样能买一包茶。杂货商包茶的时候，手里的纸却一次比一次多折进去一点。\\n\\n许多人家从早上生火到晚上吃饭，茶壶就一直放在炉边。现在，全家人喝上一天的茶，只能用早上放进去的那点茶叶。到了晚饭时分，从壶里倒出来的水几乎已经看不出颜色了。",
            "zh": "最近几批茶叶的价格涨了，连国内最偏远的村子也受到了影响。在每周一次的集市上，一枚铜币照样能买一包茶。杂货商包茶的时候，手里的纸却一次比一次多折进去一点。\\n\\n许多人家从早上生火到晚上吃饭，茶壶就一直放在炉边。现在，全家人喝上一天的茶，只能用早上放进去的那点茶叶。到了晚饭时分，从壶里倒出来的水几乎已经看不出颜色了。",
            "raw_en": "The price fetched by the latest consignments of tea has been felt even in the remotest villages of our country. At the weekly market the grocer still sells a paper of tea for the customary coin, though the paper grows smaller with each folding.\\n\\nIn many a cottage the pot stands by the hearth from dawn until supper. The same leaves must now serve the whole household so often that by evening the water scarcely takes a colour.",
            "en": "The price fetched by the latest consignments of tea has been felt even in the remotest villages of our country. At the weekly market the grocer still sells a paper of tea for the customary coin, though the paper grows smaller with each folding.\\n\\nIn many a cottage the pot stands by the hearth from dawn until supper. The same leaves must now serve the whole household so often that by evening the water scarcely takes a colour."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "negative",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = regular\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "on_action",
          "chain": [
            "four_yearly_country_pulse",
            "sol_obs_legacy_pulse"
          ],
          "guards": [
            "trigger = {\n    is_human = yes\n}",
            "limit = {\n    has_variable = sol_obs_outcome_tea\n    var:sol_obs_outcome_tea = 1\n    NOT = { sol_obs_country_visible_tea = yes }\n    NOT = { has_variable = sol_obs_legacy_cd_tea }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_legacy.102 days = 1 }",
          "source_file": "src/stable/in_game/common/on_action/SOL_obs_legacy_on_actions.txt",
          "line_number": 34,
          "conditions": [
            {
              "zh": "存在 茶结局",
              "en": "Present · tea outcome"
            },
            {
              "zh": "茶结局 = 痴迷",
              "en": "tea outcome = Obsession"
            },
            {
              "zh": "非(茶局势可见)",
              "en": "not (tea situation visible)"
            },
            {
              "zh": "茶传承冷却未生效",
              "en": "tea legacy cooldown inactive"
            }
          ],
          "weight": "20",
          "total_weight": 100
        }
      ],
      "raw": "sol_obs_legacy.102 = {\n    type = country_event\n    title = sol_obs_legacy.102.title\n    desc = sol_obs_legacy.102.desc\n    outcome = negative\n    illustration_tags = {\n        10 = regular\n        10 = interior\n    }\n    trigger = {\n        has_variable = sol_obs_outcome_tea\n        var:sol_obs_outcome_tea = 1\n        NOT = { sol_obs_country_visible_tea = yes }\n        NOT = { has_variable = sol_obs_legacy_cd_tea }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:peasants_estate background = estate_type:peasants_estate }\n        set_variable = { name = sol_obs_legacy_cd_tea value = yes years = 20 }\n    }\n    option = {\n        name = sol_obs_legacy.102.a\n        change_gold_effect = { scale = -2 }\n    }\n    option = {\n        name = sol_obs_legacy.102.b\n        add_estate_satisfaction = { type = estate_type:peasants_estate value = estate_satisfaction_mild_penalty }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_legacy.102.a\n    change_gold_effect = { scale = -2 }\n}",
          "name": {
            "key": "sol_obs_legacy.102.a",
            "raw_zh": "由国库出资补贴，平抑茶价。",
            "zh": "由国库出资补贴，平抑茶价。",
            "raw_en": "Use treasury funds to steady the price.",
            "en": "Use treasury funds to steady the price."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = -2 }",
              "value": "-2",
              "amount": "-2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 -2",
                "en": "Gold scale -2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_legacy.102.b\n    add_estate_satisfaction = { type = estate_type:peasants_estate value = estate_satisfaction_mild_penalty }\n}",
          "name": {
            "key": "sol_obs_legacy.102.b",
            "raw_zh": "市场价格总有起伏，政府管不了那么多。",
            "zh": "市场价格总有起伏，政府管不了那么多。",
            "raw_en": "Prices rise and fall; the state cannot fix everything.",
            "en": "Prices rise and fall; the state cannot fix everything."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:peasants_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "peasants_estate",
              "summary": {
                "zh": "阶层满意度 · 农民 -0.1",
                "en": "add estate satisfaction · peasants estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "存在 茶结局",
          "en": "Present · tea outcome"
        },
        {
          "zh": "茶结局 = 痴迷",
          "en": "tea outcome = Obsession"
        },
        {
          "zh": "非(茶局势可见)",
          "en": "not (tea situation visible)"
        },
        {
          "zh": "茶传承冷却未生效",
          "en": "tea legacy cooldown inactive"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:peasants_estate background = estate_type:peasants_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 农民",
            "en": "event illustration estate effect · peasants estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_legacy_cd_tea value = yes years = 20 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_legacy_cd_tea = yes",
            "en": "set variable sol_obs_legacy_cd_tea = yes"
          },
          "context": [],
          "duration": {
            "years": "20"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    has_variable = sol_obs_outcome_tea\n    var:sol_obs_outcome_tea = 1\n    NOT = { sol_obs_country_visible_tea = yes }\n    NOT = { has_variable = sol_obs_legacy_cd_tea }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:peasants_estate background = estate_type:peasants_estate }\n    set_variable = { name = sol_obs_legacy_cd_tea value = yes years = 20 }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_legacy_events.txt",
      "line_number": 117
    },
    {
      "id": "sol_obs_legacy.201",
      "namespace": "sol_obs_legacy",
      "category": "legacy",
      "game_category": "",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_legacy.201.title",
        "raw_zh": "稳定的烟草税收",
        "zh": "稳定的烟草税收",
        "raw_en": "Steady Tobacco Revenue",
        "en": "Steady Tobacco Revenue"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_legacy.201.desc",
            "raw_zh": "翻开税收账本，很少有哪笔收入像烟草税这样准时。每年收获前的几个月，其他税款常常迟迟收不上来，负责发薪的官员却能准确算出烟草税会在哪一天送到。\\n\\n这个月，运送烟叶的船队遇上逆风，耽误了行程，税款却照常送到了。一起送来的还有一封请愿书，上面盖着几家大烟草商的印章。最后一页列出了他们为连夜借钱缴税而支付的每一笔利息。",
            "zh": "翻开税收账本，很少有哪笔收入像烟草税这样准时。每年收获前的几个月，其他税款常常迟迟收不上来，负责发薪的官员却能准确算出烟草税会在哪一天送到。\\n\\n这个月，运送烟叶的船队遇上逆风，耽误了行程，税款却照常送到了。一起送来的还有一封请愿书，上面盖着几家大烟草商的印章。最后一页列出了他们为连夜借钱缴税而支付的每一笔利息。",
            "raw_en": "Few entries in the revenue books recur with such regularity as the duties on tobacco. Even in the lean months before the harvest the paymaster can predict their arrival to the day.\\n\\nThis month contrary winds have detained the ships carrying the leaf. The tax arrived on time all the same. With it came a memorial bearing the seals of the principal dealers and a reckoning of the interest they paid to raise the money overnight.",
            "en": "Few entries in the revenue books recur with such regularity as the duties on tobacco. Even in the lean months before the harvest the paymaster can predict their arrival to the day.\\n\\nThis month contrary winds have detained the ships carrying the leaf. The tax arrived on time all the same. With it came a memorial bearing the seals of the principal dealers and a reckoning of the interest they paid to raise the money overnight."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "positive",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = happy\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "on_action",
          "chain": [
            "four_yearly_country_pulse",
            "sol_obs_legacy_pulse"
          ],
          "guards": [
            "trigger = {\n    is_human = yes\n}",
            "limit = {\n    has_variable = sol_obs_outcome_tobacco\n    var:sol_obs_outcome_tobacco = 1\n    NOT = { sol_obs_country_visible_tobacco = yes }\n    NOT = { has_variable = sol_obs_legacy_cd_tobacco }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_legacy.201 days = 1 }",
          "source_file": "src/stable/in_game/common/on_action/SOL_obs_legacy_on_actions.txt",
          "line_number": 46,
          "conditions": [
            {
              "zh": "存在 烟草结局",
              "en": "Present · tobacco outcome"
            },
            {
              "zh": "烟草结局 = 痴迷",
              "en": "tobacco outcome = Obsession"
            },
            {
              "zh": "非(烟草局势可见)",
              "en": "not (tobacco situation visible)"
            },
            {
              "zh": "烟草传承冷却未生效",
              "en": "tobacco legacy cooldown inactive"
            }
          ],
          "weight": "20",
          "total_weight": 100
        }
      ],
      "raw": "sol_obs_legacy.201 = {\n    type = country_event\n    title = sol_obs_legacy.201.title\n    desc = sol_obs_legacy.201.desc\n    outcome = positive\n    illustration_tags = {\n        10 = happy\n        10 = interior\n    }\n    trigger = {\n        has_variable = sol_obs_outcome_tobacco\n        var:sol_obs_outcome_tobacco = 1\n        NOT = { sol_obs_country_visible_tobacco = yes }\n        NOT = { has_variable = sol_obs_legacy_cd_tobacco }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_legacy_cd_tobacco value = yes years = 20 }\n    }\n    option = {\n        name = sol_obs_legacy.201.a\n        change_gold_effect = { scale = 2 }\n    }\n    option = {\n        name = sol_obs_legacy.201.b\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n        change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_tiny_move_to_left }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_legacy.201.a\n    change_gold_effect = { scale = 2 }\n}",
          "name": {
            "key": "sol_obs_legacy.201.a",
            "raw_zh": "按规定全额收归国库！",
            "zh": "按规定全额收归国库！",
            "raw_en": "Collect every coin for the treasury!",
            "en": "Collect every coin for the treasury!"
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = 2 }",
              "value": "2",
              "amount": "2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 +2",
                "en": "Gold scale +2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_legacy.201.b\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }\n    change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_tiny_move_to_left }\n}",
          "name": {
            "key": "sol_obs_legacy.201.b",
            "raw_zh": "给烟草商留点周转余地。",
            "zh": "给烟草商留点周转余地。",
            "raw_en": "Give the tobacco merchants a little leeway.",
            "en": "Give the tobacco merchants a little leeway."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_bonus }",
              "value": "estate_satisfaction_mild_bonus",
              "amount": "0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 +0.1",
                "en": "add estate satisfaction · burghers estate +0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_tiny_move_to_left }",
              "value": "societal_value_tiny_move_to_left",
              "amount": "-2",
              "target": "capital_economy_vs_traditional_economy",
              "summary": {
                "zh": "社会价值观 · 资本经济 ↔ 传统经济 -2",
                "en": "change societal value · capital economy vs traditional economy -2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "存在 烟草结局",
          "en": "Present · tobacco outcome"
        },
        {
          "zh": "烟草结局 = 痴迷",
          "en": "tobacco outcome = Obsession"
        },
        {
          "zh": "非(烟草局势可见)",
          "en": "not (tobacco situation visible)"
        },
        {
          "zh": "烟草传承冷却未生效",
          "en": "tobacco legacy cooldown inactive"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_legacy_cd_tobacco value = yes years = 20 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_legacy_cd_tobacco = yes",
            "en": "set variable sol_obs_legacy_cd_tobacco = yes"
          },
          "context": [],
          "duration": {
            "years": "20"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    has_variable = sol_obs_outcome_tobacco\n    var:sol_obs_outcome_tobacco = 1\n    NOT = { sol_obs_country_visible_tobacco = yes }\n    NOT = { has_variable = sol_obs_legacy_cd_tobacco }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_legacy_cd_tobacco value = yes years = 20 }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_legacy_events.txt",
      "line_number": 146
    },
    {
      "id": "sol_obs_legacy.202",
      "namespace": "sol_obs_legacy",
      "category": "legacy",
      "game_category": "",
      "commodity": "tobacco",
      "goods": [
        "tobacco"
      ],
      "title": {
        "key": "sol_obs_legacy.202.title",
        "raw_zh": "货栈的烟头火灾",
        "zh": "货栈的烟头火灾",
        "raw_en": "Fire in the Timber Yards",
        "en": "Fire in the Timber Yards"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_legacy.202.desc",
            "raw_zh": "一个搬运工坐在木料堆旁休息，顺手在一根圆木上磕掉了烟斗里的灰。地上的刨花开始冒烟，谁也没有注意。一阵风把火苗吹到旁边仓库的屋檐下，等警钟响起，屋顶已经烧了起来。\\n\\n人们排成长队，一桶接一桶地传水，直到深夜才把火扑灭。天亮后，商人们在院子里清点损失。抢出来的货包还在滴水，他们蹲下身，从烧焦的两端辨认自家商号的标记。",
            "zh": "一个搬运工坐在木料堆旁休息，顺手在一根圆木上磕掉了烟斗里的灰。地上的刨花开始冒烟，谁也没有注意。一阵风把火苗吹到旁边仓库的屋檐下，等警钟响起，屋顶已经烧了起来。\\n\\n人们排成长队，一桶接一桶地传水，直到深夜才把火扑灭。天亮后，商人们在院子里清点损失。抢出来的货包还在滴水，他们蹲下身，从烧焦的两端辨认自家商号的标记。",
            "raw_en": "A porter resting beside a stack of timber knocked the ashes from his pipe against a log. The shavings smouldered unnoticed until a gust drove the flames under the eaves of the nearest warehouse. When the alarm sounded the roof was alight.\\n\\nThe bucket line worked far into the night. At dawn the merchants reckoned their losses, picking out the marks of their houses on the charred ends of bales still dripping in the yard.",
            "en": "A porter resting beside a stack of timber knocked the ashes from his pipe against a log. The shavings smouldered unnoticed until a gust drove the flames under the eaves of the nearest warehouse. When the alarm sounded the roof was alight.\\n\\nThe bucket line worked far into the night. At dawn the merchants reckoned their losses, picking out the marks of their houses on the charred ends of bales still dripping in the yard."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "negative",
      "image": "",
      "illustration": "illustration_tags = {\n    10 = angry\n    10 = interior\n}",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "on_action",
          "chain": [
            "four_yearly_country_pulse",
            "sol_obs_legacy_pulse"
          ],
          "guards": [
            "trigger = {\n    is_human = yes\n}",
            "limit = {\n    has_variable = sol_obs_outcome_tobacco\n    var:sol_obs_outcome_tobacco = 1\n    NOT = { sol_obs_country_visible_tobacco = yes }\n    NOT = { has_variable = sol_obs_legacy_cd_tobacco }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_legacy.202 days = 1 }",
          "source_file": "src/stable/in_game/common/on_action/SOL_obs_legacy_on_actions.txt",
          "line_number": 47,
          "conditions": [
            {
              "zh": "存在 烟草结局",
              "en": "Present · tobacco outcome"
            },
            {
              "zh": "烟草结局 = 痴迷",
              "en": "tobacco outcome = Obsession"
            },
            {
              "zh": "非(烟草局势可见)",
              "en": "not (tobacco situation visible)"
            },
            {
              "zh": "烟草传承冷却未生效",
              "en": "tobacco legacy cooldown inactive"
            }
          ],
          "weight": "20",
          "total_weight": 100
        }
      ],
      "raw": "sol_obs_legacy.202 = {\n    type = country_event\n    title = sol_obs_legacy.202.title\n    desc = sol_obs_legacy.202.desc\n    outcome = negative\n    illustration_tags = {\n        10 = angry\n        10 = interior\n    }\n    trigger = {\n        has_variable = sol_obs_outcome_tobacco\n        var:sol_obs_outcome_tobacco = 1\n        NOT = { sol_obs_country_visible_tobacco = yes }\n        NOT = { has_variable = sol_obs_legacy_cd_tobacco }\n    }\n    immediate = {\n        event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n        set_variable = { name = sol_obs_legacy_cd_tobacco value = yes years = 20 }\n    }\n    option = {\n        name = sol_obs_legacy.202.a\n        change_gold_effect = { scale = -2 }\n    }\n    option = {\n        name = sol_obs_legacy.202.b\n        add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n        change_societal_value = { type = traditionalist_vs_innovative value = societal_value_tiny_move_to_left }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_legacy.202.a\n    change_gold_effect = { scale = -2 }\n}",
          "name": {
            "key": "sol_obs_legacy.202.a",
            "raw_zh": "拨款添置消防水泵和水桶。",
            "zh": "拨款添置消防水泵和水桶。",
            "raw_en": "Fund new fire pumps and buckets.",
            "en": "Fund new fire pumps and buckets."
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "change_gold_effect",
              "raw": "change_gold_effect = { scale = -2 }",
              "value": "-2",
              "amount": "-2",
              "target": "",
              "summary": {
                "zh": "金钱倍率 -2",
                "en": "Gold scale -2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "change_gold_effect"
              ],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_legacy.202.b\n    add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }\n    change_societal_value = { type = traditionalist_vs_innovative value = societal_value_tiny_move_to_left }\n}",
          "name": {
            "key": "sol_obs_legacy.202.b",
            "raw_zh": "以后货栈附近一律不准抽烟！",
            "zh": "以后货栈附近一律不准抽烟！",
            "raw_en": "No smoking near the warehouses from now on!",
            "en": "No smoking near the warehouses from now on!"
          },
          "trigger": "",
          "custom_tooltips": [],
          "ai": null,
          "effects": [
            {
              "action": "add_estate_satisfaction",
              "raw": "add_estate_satisfaction = { type = estate_type:burghers_estate value = estate_satisfaction_mild_penalty }",
              "value": "estate_satisfaction_mild_penalty",
              "amount": "-0.1",
              "target": "burghers_estate",
              "summary": {
                "zh": "阶层满意度 · 市民 -0.1",
                "en": "add estate satisfaction · burghers estate -0.1"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "change_societal_value",
              "raw": "change_societal_value = { type = traditionalist_vs_innovative value = societal_value_tiny_move_to_left }",
              "value": "societal_value_tiny_move_to_left",
              "amount": "-2",
              "target": "traditionalist_vs_innovative",
              "summary": {
                "zh": "社会价值观 · 守旧 ↔ 创新 -2",
                "en": "change societal value · traditionalist vs innovative -2"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [
        {
          "zh": "存在 烟草结局",
          "en": "Present · tobacco outcome"
        },
        {
          "zh": "烟草结局 = 痴迷",
          "en": "tobacco outcome = Obsession"
        },
        {
          "zh": "非(烟草局势可见)",
          "en": "not (tobacco situation visible)"
        },
        {
          "zh": "烟草传承冷却未生效",
          "en": "tobacco legacy cooldown inactive"
        }
      ],
      "immediate_effects": [
        {
          "action": "event_illustration_estate_effect",
          "raw": "event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }",
          "value": "",
          "amount": "",
          "target": "",
          "summary": {
            "zh": "阶层插画 · 市民",
            "en": "event illustration estate effect · burghers estate"
          },
          "context": [],
          "duration": {},
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        },
        {
          "action": "set_variable",
          "raw": "set_variable = { name = sol_obs_legacy_cd_tobacco value = yes years = 20 }",
          "value": "yes",
          "amount": "yes",
          "target": "",
          "summary": {
            "zh": "设置变量 sol_obs_legacy_cd_tobacco = yes",
            "en": "set variable sol_obs_legacy_cd_tobacco = yes"
          },
          "context": [],
          "duration": {
            "years": "20"
          },
          "refs": [],
          "scripts": [],
          "follow_up": [],
          "tooltip": null
        }
      ],
      "after_effects": [],
      "trigger": "trigger = {\n    has_variable = sol_obs_outcome_tobacco\n    var:sol_obs_outcome_tobacco = 1\n    NOT = { sol_obs_country_visible_tobacco = yes }\n    NOT = { has_variable = sol_obs_legacy_cd_tobacco }\n}",
      "immediate": "immediate = {\n    event_illustration_estate_effect = { foreground = estate_type:burghers_estate background = estate_type:burghers_estate }\n    set_variable = { name = sol_obs_legacy_cd_tobacco value = yes years = 20 }\n}",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_legacy_events.txt",
      "line_number": 176
    },
    {
      "id": "sol_obs_tea_pivot.1",
      "namespace": "sol_obs_tea_pivot",
      "category": "situation_core",
      "game_category": "situation_event",
      "commodity": "shared",
      "goods": [
        "coffee",
        "tea"
      ],
      "title": {
        "key": "sol_obs_tea_pivot.1.title",
        "raw_zh": "饮茶渐成风尚",
        "zh": "饮茶渐成风尚",
        "raw_en": "A Turn Toward Tea",
        "en": "A Turn Toward Tea"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_tea_pivot.1.desc",
            "raw_zh": "在富裕人家留宿的客人，清早醒来最先听到的往往是厨房里磨咖啡豆的声音。多年来，咖啡一直是我国早餐桌上的主角，商人们从没想过咖啡会失去[sol_obs_incumbency|e]的优势。\\n\\n新一轮[sol_obs_wave|e]把茶叶带进了这些家庭。早市上，出来采购的佣人开始仔细挑选一小包一小包的茶叶。街角那位专修咖啡磨的铜匠门前，整整齐齐摆着一排等着换壶嘴的水壶。",
            "zh": "在富裕人家留宿的客人，清早醒来最先听到的往往是厨房里磨咖啡豆的声音。多年来，咖啡一直是我国早餐桌上的主角，商人们从没想过咖啡会失去[sol_obs_incumbency|e]的优势。\\n\\n新一轮[sol_obs_wave|e]把茶叶带进了这些家庭。早市上，出来采购的佣人开始仔细挑选一小包一小包的茶叶。街角那位专修咖啡磨的铜匠门前，整整齐齐摆着一排等着换壶嘴的水壶。",
            "raw_en": "Coffee so dominates our tables that merchants have long reckoned its [sol_obs_incumbency|e] secure. In a well-appointed house the turning of the mill in the kitchen is the first sound a guest hears upon waking.\\n\\nThe latest [sol_obs_wave|e] has carried tea into these very households. At the morning market the servants now linger over little packets of leaf, and the coppersmith who mends the mills has a row of kettles waiting at his door for new spouts.",
            "en": "Coffee so dominates our tables that merchants have long reckoned its [sol_obs_incumbency|e] secure. In a well-appointed house the turning of the mill in the kitchen is the first sound a guest hears upon waking.\\n\\nThe latest [sol_obs_wave|e] has carried tea into these very households. At the morning market the servants now linger over little packets of leaf, and the coppersmith who mends the mills has a row of kettles waiting at his door for new spouts."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/illustrations/situation/sol_obs_tea_pivot.dds",
      "illustration": "",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "on_action",
          "chain": [
            "weather_monthly_pulse",
            "sol_obs_monthly_pulse",
            "sol_obs_month_step",
            "sol_obs_update_country_tea"
          ],
          "guards": [
            "trigger = {\n    has_global_variable = sol_obs_initialized\n}",
            "limit = {\n    global_var:sol_obs_cycle = 1\n}",
            "limit = {\n    sol_obs_incumbent = 1\n    NOT = { has_variable = sol_obs_tea_pivot_done }\n    NOT = { has_variable = sol_obs_tea_pivot_offered }\n    NOT = { has_variable = sol_obs_outcome_tea }\n    OR = {\n        local_var:sol_obs_count20_coffee >= local_var:sol_obs_acquire20\n        var:sol_obs_outcome_coffee ?= 1\n    }\n    OR = {\n        local_var:sol_obs_count20_tea >= local_var:sol_obs_acquire20\n        AND = {\n            capital ?= { has_owner = yes owner = prev sol_obs_x_tea >= 20 }\n            local_var:sol_obs_count20_tea >= local_var:sol_obs_acquire_cap\n        }\n    }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_tea_pivot.1 days = 1 }",
          "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt",
          "line_number": 2237,
          "conditions": [
            {
              "zh": "主导饮品 = 咖啡",
              "en": "sol obs incumbent = coffee"
            },
            {
              "zh": "不存在 已完成饮品转向",
              "en": "Absent · sol obs tea pivot done"
            },
            {
              "zh": "不存在 已提出饮品转向",
              "en": "Absent · sol obs tea pivot offered"
            },
            {
              "zh": "茶结局尚未确定",
              "en": "tea outcome unsettled"
            },
            {
              "zh": "(咖啡热度 ≥20 的地点数 >= local_var:sol_obs_acquire20 或 咖啡结局 ?= 痴迷)",
              "en": "(coffee locations at heat ≥20 >= local var:sol obs acquire20 or coffee outcome ?= Obsession)"
            },
            {
              "zh": "(茶热度 ≥20 的地点数 >= local_var:sol_obs_acquire20 或 (首都 (有所有者 · 所有者 = prev · 茶热度 >= 20) 且 茶热度 ≥20 的地点数 >= local_var:sol_obs_acquire_cap))",
              "en": "(tea locations at heat ≥20 >= local var:sol obs acquire20 or (capital (has owner · owner = prev · tea heat >= 20) and tea locations at heat ≥20 >= local var:sol obs acquire cap))"
            }
          ]
        }
      ],
      "raw": "sol_obs_tea_pivot.1 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_tea_pivot.1.title\n    desc = sol_obs_tea_pivot.1.desc\n    outcome = neutral\n    image = \"gfx/interface/illustrations/situation/sol_obs_tea_pivot.dds\"\n    option = {\n        name = sol_obs_tea_pivot.1.a\n        custom_tooltip = sol_obs_tea_pivot.1.a.tt\n        hidden_effect = {\n            sol_obs_tea_trade_pivot = yes\n        }\n        sol_obs_change_stance_tea = { value = 15 }\n        sol_obs_change_stance_coffee = { value = -15 }\n        ai_chance = {\n            factor = 1\n            modifier = {\n                factor = 3\n                OR = {\n                    tag = ENG\n                    tag = GBR\n                    tag = HOL\n                    tag = NED\n                    tag = POR\n                    tag = MOS\n                    tag = RUS\n                    culture = {\n                        OR = {\n                            has_culture_group = culture_group:british_group\n                            has_culture_group = culture_group:netherlandish_group\n                            has_culture_group = culture_group:russian_group\n                            has_culture_group = culture_group:chinese_group\n                            has_culture_group = culture_group:japanese_group\n                        }\n                    }\n                    culture = culture:korean_culture\n                    religion.group = religion_group:buddhist\n                }\n            }\n        }\n    }\n    option = {\n        name = sol_obs_tea_pivot.1.b\n        custom_tooltip = sol_obs_tea_pivot.1.b.tt\n        hidden_effect = {\n            set_variable = { name = sol_obs_tea_pivot_done value = 1 }\n        }\n        sol_obs_change_stance_coffee = { value = 15 }\n        sol_obs_change_stance_tea = { value = -15 }\n        ai_chance = {\n            factor = 1\n            modifier = {\n                factor = 3\n                OR = {\n                    tag = FRA\n                    tag = HAB\n                    tag = VEN\n                    tag = TUR\n                    tag = MAM\n                    tag = YEM\n                    culture = {\n                        OR = {\n                            has_culture_group = culture_group:french_group\n                            has_culture_group = culture_group:german_group\n                            has_culture_group = culture_group:italian_group\n                            has_culture_group = culture_group:iberian_group\n                        }\n                    }\n                    religion.group = religion_group:muslim\n                }\n            }\n        }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_tea_pivot.1.a\n    custom_tooltip = sol_obs_tea_pivot.1.a.tt\n    hidden_effect = {\n        sol_obs_tea_trade_pivot = yes\n    }\n    sol_obs_change_stance_tea = { value = 15 }\n    sol_obs_change_stance_coffee = { value = -15 }\n    ai_chance = {\n        factor = 1\n        modifier = {\n            factor = 3\n            OR = {\n                tag = ENG\n                tag = GBR\n                tag = HOL\n                tag = NED\n                tag = POR\n                tag = MOS\n                tag = RUS\n                culture = {\n                    OR = {\n                        has_culture_group = culture_group:british_group\n                        has_culture_group = culture_group:netherlandish_group\n                        has_culture_group = culture_group:russian_group\n                        has_culture_group = culture_group:chinese_group\n                        has_culture_group = culture_group:japanese_group\n                    }\n                }\n                culture = culture:korean_culture\n                religion.group = religion_group:buddhist\n            }\n        }\n    }\n}",
          "name": {
            "key": "sol_obs_tea_pivot.1.a",
            "raw_zh": "扶持茶叶贸易",
            "zh": "扶持茶叶贸易",
            "raw_en": "Support the Tea Trade",
            "en": "Support the Tea Trade"
          },
          "trigger": "",
          "custom_tooltips": [
            {
              "key": "sol_obs_tea_pivot.1.a.tt",
              "raw_zh": "茶叶取代咖啡，取得[sol_obs_incumbency|e]，传播加速持续五年。咖啡[sol_obs_heat|e]下降。",
              "zh": "茶叶取代咖啡，取得[sol_obs_incumbency|e]，传播加速持续五年。咖啡[sol_obs_heat|e]下降。",
              "raw_en": "Tea takes [sol_obs_incumbency|e] from coffee and spreads faster for five years. Coffee [sol_obs_heat|e] falls.",
              "en": "Tea takes [sol_obs_incumbency|e] from coffee and spreads faster for five years. Coffee [sol_obs_heat|e] falls."
            }
          ],
          "ai": {
            "kind": "ai_chance",
            "raw": "ai_chance = {\n    factor = 1\n    modifier = {\n        factor = 3\n        OR = {\n            tag = ENG\n            tag = GBR\n            tag = HOL\n            tag = NED\n            tag = POR\n            tag = MOS\n            tag = RUS\n            culture = {\n                OR = {\n                    has_culture_group = culture_group:british_group\n                    has_culture_group = culture_group:netherlandish_group\n                    has_culture_group = culture_group:russian_group\n                    has_culture_group = culture_group:chinese_group\n                    has_culture_group = culture_group:japanese_group\n                }\n            }\n            culture = culture:korean_culture\n            religion.group = religion_group:buddhist\n        }\n    }\n}",
            "base": "1",
            "factors": [
              {
                "operations": [
                  "factor = 3"
                ],
                "condition": "OR = {\n    tag = ENG\n    tag = GBR\n    tag = HOL\n    tag = NED\n    tag = POR\n    tag = MOS\n    tag = RUS\n    culture = {\n        OR = {\n            has_culture_group = culture_group:british_group\n            has_culture_group = culture_group:netherlandish_group\n            has_culture_group = culture_group:russian_group\n            has_culture_group = culture_group:chinese_group\n            has_culture_group = culture_group:japanese_group\n        }\n    }\n    culture = culture:korean_culture\n    religion.group = religion_group:buddhist\n}"
              }
            ]
          },
          "effects": [
            {
              "action": "sol_obs_tea_trade_pivot",
              "raw": "sol_obs_tea_trade_pivot = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "贸易重心转向茶",
                "en": "Shift trade to tea"
              },
              "context": [
                {
                  "zh": "隐藏效果",
                  "en": "hidden effect"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_tea_trade_pivot",
                "sol_obs_commit_heat_coffee",
                "sol_obs_commit_heat_tea"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 15",
                "en": "Increase tea [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 15",
                "en": "Decrease coffee [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_tea_pivot.1.b\n    custom_tooltip = sol_obs_tea_pivot.1.b.tt\n    hidden_effect = {\n        set_variable = { name = sol_obs_tea_pivot_done value = 1 }\n    }\n    sol_obs_change_stance_coffee = { value = 15 }\n    sol_obs_change_stance_tea = { value = -15 }\n    ai_chance = {\n        factor = 1\n        modifier = {\n            factor = 3\n            OR = {\n                tag = FRA\n                tag = HAB\n                tag = VEN\n                tag = TUR\n                tag = MAM\n                tag = YEM\n                culture = {\n                    OR = {\n                        has_culture_group = culture_group:french_group\n                        has_culture_group = culture_group:german_group\n                        has_culture_group = culture_group:italian_group\n                        has_culture_group = culture_group:iberian_group\n                    }\n                }\n                religion.group = religion_group:muslim\n            }\n        }\n    }\n}",
          "name": {
            "key": "sol_obs_tea_pivot.1.b",
            "raw_zh": "继续支持咖啡",
            "zh": "继续支持咖啡",
            "raw_en": "Stand by Coffee",
            "en": "Stand by Coffee"
          },
          "trigger": "",
          "custom_tooltips": [
            {
              "key": "sol_obs_tea_pivot.1.b.tt",
              "raw_zh": "咖啡保留[sol_obs_incumbency|e]。",
              "zh": "咖啡保留[sol_obs_incumbency|e]。",
              "raw_en": "Coffee keeps [sol_obs_incumbency|e].",
              "en": "Coffee keeps [sol_obs_incumbency|e]."
            }
          ],
          "ai": {
            "kind": "ai_chance",
            "raw": "ai_chance = {\n    factor = 1\n    modifier = {\n        factor = 3\n        OR = {\n            tag = FRA\n            tag = HAB\n            tag = VEN\n            tag = TUR\n            tag = MAM\n            tag = YEM\n            culture = {\n                OR = {\n                    has_culture_group = culture_group:french_group\n                    has_culture_group = culture_group:german_group\n                    has_culture_group = culture_group:italian_group\n                    has_culture_group = culture_group:iberian_group\n                }\n            }\n            religion.group = religion_group:muslim\n        }\n    }\n}",
            "base": "1",
            "factors": [
              {
                "operations": [
                  "factor = 3"
                ],
                "condition": "OR = {\n    tag = FRA\n    tag = HAB\n    tag = VEN\n    tag = TUR\n    tag = MAM\n    tag = YEM\n    culture = {\n        OR = {\n            has_culture_group = culture_group:french_group\n            has_culture_group = culture_group:german_group\n            has_culture_group = culture_group:italian_group\n            has_culture_group = culture_group:iberian_group\n        }\n    }\n    religion.group = religion_group:muslim\n}"
              }
            ]
          },
          "effects": [
            {
              "action": "set_variable",
              "raw": "set_variable = { name = sol_obs_tea_pivot_done value = 1 }",
              "value": "1",
              "amount": "1",
              "target": "",
              "summary": {
                "zh": "设置变量 sol_obs_tea_pivot_done = 1",
                "en": "set variable sol_obs_tea_pivot_done = 1"
              },
              "context": [
                {
                  "zh": "隐藏效果",
                  "en": "hidden effect"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 15",
                "en": "Increase coffee [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 15",
                "en": "Decrease tea [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [],
      "immediate_effects": [],
      "after_effects": [],
      "trigger": "",
      "immediate": "",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_events.txt",
      "line_number": 4
    },
    {
      "id": "sol_obs_tea_pivot.2",
      "namespace": "sol_obs_tea_pivot",
      "category": "situation_core",
      "game_category": "situation_event",
      "commodity": "shared",
      "goods": [
        "coffee",
        "tea"
      ],
      "title": {
        "key": "sol_obs_tea_pivot.2.title",
        "raw_zh": "咖啡渐成风尚",
        "zh": "咖啡渐成风尚",
        "raw_en": "A Turn Toward Coffee",
        "en": "A Turn Toward Coffee"
      },
      "desc": [
        {
          "text": {
            "key": "sol_obs_tea_pivot.2.desc",
            "raw_zh": "几代茶商都受益于茶叶的[sol_obs_incumbency|e]。城里每逢有人结婚，亲友们去新娘家看嫁妆，总能在最显眼的地方看到一套精美的瓷杯，旁边配着一只装茶叶的小罐子。\\n\\n最近，咖啡掀起的[sol_obs_wave|e]也传到了新婚夫妇的家里。公证人登记财物时，经常要在那几件熟悉的瓷器下面多写一行。新添的是一台小巧的黄铜咖啡磨，磨身上往往还刻着夫妻两人的名字。",
            "zh": "几代茶商都受益于茶叶的[sol_obs_incumbency|e]。城里每逢有人结婚，亲友们去新娘家看嫁妆，总能在最显眼的地方看到一套精美的瓷杯，旁边配着一只装茶叶的小罐子。\\n\\n最近，咖啡掀起的[sol_obs_wave|e]也传到了新婚夫妇的家里。公证人登记财物时，经常要在那几件熟悉的瓷器下面多写一行。新添的是一台小巧的黄铜咖啡磨，磨身上往往还刻着夫妻两人的名字。",
            "raw_en": "For generations the tea dealers have enjoyed all the advantages of [sol_obs_incumbency|e]. At every wedding among our townsfolk a set of fine cups and a tea caddy have held pride of place among the bride's possessions.\\n\\nA [sol_obs_wave|e] for coffee has lately reached the bridal chamber. In our notaries' marriage inventories a curious item now appears alongside the familiar porcelain. It is a small brass mill, often engraved with the names of the happy pair.",
            "en": "For generations the tea dealers have enjoyed all the advantages of [sol_obs_incumbency|e]. At every wedding among our townsfolk a set of fine cups and a tea caddy have held pride of place among the bride's possessions.\\n\\nA [sol_obs_wave|e] for coffee has lately reached the bridal chamber. In our notaries' marriage inventories a curious item now appears alongside the familiar porcelain. It is a small brass mill, often engraved with the names of the happy pair."
          },
          "condition": ""
        }
      ],
      "historical_info": null,
      "type": "country_event",
      "outcome": "neutral",
      "image": "gfx/interface/illustrations/situation/sol_obs_tea_pivot.dds",
      "illustration": "",
      "dynamic_historical_event": null,
      "firing_sources": [
        {
          "kind": "on_action",
          "chain": [
            "weather_monthly_pulse",
            "sol_obs_monthly_pulse",
            "sol_obs_month_step",
            "sol_obs_update_country_coffee"
          ],
          "guards": [
            "trigger = {\n    has_global_variable = sol_obs_initialized\n}",
            "limit = {\n    OR = {\n        NOT = { has_global_variable = sol_obs_cycle }\n        global_var:sol_obs_cycle = 0\n    }\n}",
            "limit = {\n    sol_obs_incumbent = 2\n    NOT = { has_variable = sol_obs_tea_pivot_done }\n    NOT = { has_variable = sol_obs_tea_pivot_offered }\n    NOT = { has_variable = sol_obs_outcome_coffee }\n    OR = {\n        local_var:sol_obs_count20_tea >= local_var:sol_obs_acquire20\n        var:sol_obs_outcome_tea ?= 1\n        capital ?= { market ?= { location ?= { has_variable = sol_obs_mkt_origin_tea } } }\n    }\n    OR = {\n        local_var:sol_obs_count20_coffee >= local_var:sol_obs_acquire20\n        AND = {\n            capital ?= { has_owner = yes owner = prev sol_obs_x_coffee >= 20 }\n            local_var:sol_obs_count20_coffee >= local_var:sol_obs_acquire_cap\n        }\n    }\n}"
          ],
          "delay": {
            "days": "1"
          },
          "dispatch": "trigger_event_non_silently = { id = sol_obs_tea_pivot.2 days = 1 }",
          "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt",
          "line_number": 1861,
          "conditions": [
            {
              "zh": "主导饮品 = 茶",
              "en": "sol obs incumbent = tea"
            },
            {
              "zh": "不存在 已完成饮品转向",
              "en": "Absent · sol obs tea pivot done"
            },
            {
              "zh": "不存在 已提出饮品转向",
              "en": "Absent · sol obs tea pivot offered"
            },
            {
              "zh": "咖啡结局尚未确定",
              "en": "coffee outcome unsettled"
            },
            {
              "zh": "(茶热度 ≥20 的地点数 >= local_var:sol_obs_acquire20 或 茶结局 ?= 痴迷 或 首都 (市场 (地点 (存在 茶市场起源))))",
              "en": "(tea locations at heat ≥20 >= local var:sol obs acquire20 or tea outcome ?= Obsession or capital (market (location (Present · tea market origin))))"
            },
            {
              "zh": "(咖啡热度 ≥20 的地点数 >= local_var:sol_obs_acquire20 或 (首都 (有所有者 · 所有者 = prev · 咖啡热度 >= 20) 且 咖啡热度 ≥20 的地点数 >= local_var:sol_obs_acquire_cap))",
              "en": "(coffee locations at heat ≥20 >= local var:sol obs acquire20 or (capital (has owner · owner = prev · coffee heat >= 20) and coffee locations at heat ≥20 >= local var:sol obs acquire cap))"
            }
          ]
        }
      ],
      "raw": "sol_obs_tea_pivot.2 = {\n    type = country_event\n    category = situation_event\n    title = sol_obs_tea_pivot.2.title\n    desc = sol_obs_tea_pivot.2.desc\n    outcome = neutral\n    image = \"gfx/interface/illustrations/situation/sol_obs_tea_pivot.dds\"\n    option = {\n        name = sol_obs_tea_pivot.2.a\n        custom_tooltip = sol_obs_tea_pivot.2.a.tt\n        hidden_effect = {\n            sol_obs_coffee_trade_pivot = yes\n        }\n        sol_obs_change_stance_coffee = { value = 15 }\n        sol_obs_change_stance_tea = { value = -15 }\n        ai_chance = {\n            factor = 1\n            modifier = {\n                factor = 3\n                OR = {\n                    tag = FRA\n                    tag = HAB\n                    tag = VEN\n                    tag = TUR\n                    tag = MAM\n                    tag = YEM\n                    culture = {\n                        OR = {\n                            has_culture_group = culture_group:french_group\n                            has_culture_group = culture_group:german_group\n                            has_culture_group = culture_group:italian_group\n                            has_culture_group = culture_group:iberian_group\n                        }\n                    }\n                    religion.group = religion_group:muslim\n                }\n            }\n        }\n    }\n    option = {\n        name = sol_obs_tea_pivot.2.b\n        custom_tooltip = sol_obs_tea_pivot.2.b.tt\n        hidden_effect = {\n            set_variable = { name = sol_obs_tea_pivot_done value = 1 }\n        }\n        sol_obs_change_stance_tea = { value = 15 }\n        sol_obs_change_stance_coffee = { value = -15 }\n        ai_chance = {\n            factor = 1\n            modifier = {\n                factor = 3\n                OR = {\n                    tag = ENG\n                    tag = GBR\n                    tag = HOL\n                    tag = NED\n                    tag = POR\n                    tag = MOS\n                    tag = RUS\n                    culture = {\n                        OR = {\n                            has_culture_group = culture_group:british_group\n                            has_culture_group = culture_group:netherlandish_group\n                            has_culture_group = culture_group:russian_group\n                            has_culture_group = culture_group:chinese_group\n                            has_culture_group = culture_group:japanese_group\n                        }\n                    }\n                    culture = culture:korean_culture\n                    religion.group = religion_group:buddhist\n                }\n            }\n        }\n    }\n}",
      "options": [
        {
          "raw": "option = {\n    name = sol_obs_tea_pivot.2.a\n    custom_tooltip = sol_obs_tea_pivot.2.a.tt\n    hidden_effect = {\n        sol_obs_coffee_trade_pivot = yes\n    }\n    sol_obs_change_stance_coffee = { value = 15 }\n    sol_obs_change_stance_tea = { value = -15 }\n    ai_chance = {\n        factor = 1\n        modifier = {\n            factor = 3\n            OR = {\n                tag = FRA\n                tag = HAB\n                tag = VEN\n                tag = TUR\n                tag = MAM\n                tag = YEM\n                culture = {\n                    OR = {\n                        has_culture_group = culture_group:french_group\n                        has_culture_group = culture_group:german_group\n                        has_culture_group = culture_group:italian_group\n                        has_culture_group = culture_group:iberian_group\n                    }\n                }\n                religion.group = religion_group:muslim\n            }\n        }\n    }\n}",
          "name": {
            "key": "sol_obs_tea_pivot.2.a",
            "raw_zh": "扶持咖啡贸易",
            "zh": "扶持咖啡贸易",
            "raw_en": "Support the Coffee Trade",
            "en": "Support the Coffee Trade"
          },
          "trigger": "",
          "custom_tooltips": [
            {
              "key": "sol_obs_tea_pivot.2.a.tt",
              "raw_zh": "咖啡取代茶叶，取得[sol_obs_incumbency|e]，传播加速持续五年。茶叶[sol_obs_heat|e]下降。",
              "zh": "咖啡取代茶叶，取得[sol_obs_incumbency|e]，传播加速持续五年。茶叶[sol_obs_heat|e]下降。",
              "raw_en": "Coffee takes [sol_obs_incumbency|e] from tea and spreads faster for five years. Tea [sol_obs_heat|e] falls.",
              "en": "Coffee takes [sol_obs_incumbency|e] from tea and spreads faster for five years. Tea [sol_obs_heat|e] falls."
            }
          ],
          "ai": {
            "kind": "ai_chance",
            "raw": "ai_chance = {\n    factor = 1\n    modifier = {\n        factor = 3\n        OR = {\n            tag = FRA\n            tag = HAB\n            tag = VEN\n            tag = TUR\n            tag = MAM\n            tag = YEM\n            culture = {\n                OR = {\n                    has_culture_group = culture_group:french_group\n                    has_culture_group = culture_group:german_group\n                    has_culture_group = culture_group:italian_group\n                    has_culture_group = culture_group:iberian_group\n                }\n            }\n            religion.group = religion_group:muslim\n        }\n    }\n}",
            "base": "1",
            "factors": [
              {
                "operations": [
                  "factor = 3"
                ],
                "condition": "OR = {\n    tag = FRA\n    tag = HAB\n    tag = VEN\n    tag = TUR\n    tag = MAM\n    tag = YEM\n    culture = {\n        OR = {\n            has_culture_group = culture_group:french_group\n            has_culture_group = culture_group:german_group\n            has_culture_group = culture_group:italian_group\n            has_culture_group = culture_group:iberian_group\n        }\n    }\n    religion.group = religion_group:muslim\n}"
              }
            ]
          },
          "effects": [
            {
              "action": "sol_obs_coffee_trade_pivot",
              "raw": "sol_obs_coffee_trade_pivot = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "贸易重心转向咖啡",
                "en": "Shift trade to coffee"
              },
              "context": [
                {
                  "zh": "隐藏效果",
                  "en": "hidden effect"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_coffee_trade_pivot",
                "sol_obs_commit_heat_tea",
                "sol_obs_commit_heat_coffee"
              ],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 15",
                "en": "Increase coffee [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 15",
                "en": "Decrease tea [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        },
        {
          "raw": "option = {\n    name = sol_obs_tea_pivot.2.b\n    custom_tooltip = sol_obs_tea_pivot.2.b.tt\n    hidden_effect = {\n        set_variable = { name = sol_obs_tea_pivot_done value = 1 }\n    }\n    sol_obs_change_stance_tea = { value = 15 }\n    sol_obs_change_stance_coffee = { value = -15 }\n    ai_chance = {\n        factor = 1\n        modifier = {\n            factor = 3\n            OR = {\n                tag = ENG\n                tag = GBR\n                tag = HOL\n                tag = NED\n                tag = POR\n                tag = MOS\n                tag = RUS\n                culture = {\n                    OR = {\n                        has_culture_group = culture_group:british_group\n                        has_culture_group = culture_group:netherlandish_group\n                        has_culture_group = culture_group:russian_group\n                        has_culture_group = culture_group:chinese_group\n                        has_culture_group = culture_group:japanese_group\n                    }\n                }\n                culture = culture:korean_culture\n                religion.group = religion_group:buddhist\n            }\n        }\n    }\n}",
          "name": {
            "key": "sol_obs_tea_pivot.2.b",
            "raw_zh": "继续支持茶叶",
            "zh": "继续支持茶叶",
            "raw_en": "Stand by Tea",
            "en": "Stand by Tea"
          },
          "trigger": "",
          "custom_tooltips": [
            {
              "key": "sol_obs_tea_pivot.2.b.tt",
              "raw_zh": "茶叶保留[sol_obs_incumbency|e]。",
              "zh": "茶叶保留[sol_obs_incumbency|e]。",
              "raw_en": "Tea keeps [sol_obs_incumbency|e].",
              "en": "Tea keeps [sol_obs_incumbency|e]."
            }
          ],
          "ai": {
            "kind": "ai_chance",
            "raw": "ai_chance = {\n    factor = 1\n    modifier = {\n        factor = 3\n        OR = {\n            tag = ENG\n            tag = GBR\n            tag = HOL\n            tag = NED\n            tag = POR\n            tag = MOS\n            tag = RUS\n            culture = {\n                OR = {\n                    has_culture_group = culture_group:british_group\n                    has_culture_group = culture_group:netherlandish_group\n                    has_culture_group = culture_group:russian_group\n                    has_culture_group = culture_group:chinese_group\n                    has_culture_group = culture_group:japanese_group\n                }\n            }\n            culture = culture:korean_culture\n            religion.group = religion_group:buddhist\n        }\n    }\n}",
            "base": "1",
            "factors": [
              {
                "operations": [
                  "factor = 3"
                ],
                "condition": "OR = {\n    tag = ENG\n    tag = GBR\n    tag = HOL\n    tag = NED\n    tag = POR\n    tag = MOS\n    tag = RUS\n    culture = {\n        OR = {\n            has_culture_group = culture_group:british_group\n            has_culture_group = culture_group:netherlandish_group\n            has_culture_group = culture_group:russian_group\n            has_culture_group = culture_group:chinese_group\n            has_culture_group = culture_group:japanese_group\n        }\n    }\n    culture = culture:korean_culture\n    religion.group = religion_group:buddhist\n}"
              }
            ]
          },
          "effects": [
            {
              "action": "set_variable",
              "raw": "set_variable = { name = sol_obs_tea_pivot_done value = 1 }",
              "value": "1",
              "amount": "1",
              "target": "",
              "summary": {
                "zh": "设置变量 sol_obs_tea_pivot_done = 1",
                "en": "set variable sol_obs_tea_pivot_done = 1"
              },
              "context": [
                {
                  "zh": "隐藏效果",
                  "en": "hidden effect"
                }
              ],
              "duration": {},
              "refs": [],
              "scripts": [],
              "follow_up": [],
              "tooltip": null
            },
            {
              "action": "sol_obs_change_stance_tea",
              "raw": "sol_obs_change_stance_tea = { value = 15 }",
              "value": "15",
              "amount": "15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 15",
                "en": "Increase tea [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_tea"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_TEA_GLOBAL",
                "raw_zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 $VALUE|0Y$",
                "zh": "风尚尚未定型时，茶叶[sol_obs_stance|e]提高 $VALUE|0Y$",
                "raw_en": "Increase tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Increase tea [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            },
            {
              "action": "sol_obs_change_stance_coffee",
              "raw": "sol_obs_change_stance_coffee = { value = -15 }",
              "value": "-15",
              "amount": "-15",
              "target": "",
              "summary": {
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 15",
                "en": "Decrease coffee [sol_obs_stance|e] by 15 if the fashion is unsettled"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "sol_obs_change_stance_coffee"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "SOL_OBS_CHANGE_STANCE_COFFEE_GLOBAL_NEG",
                "raw_zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "zh": "风尚尚未定型时，咖啡[sol_obs_stance|e]降低 $VALUE|0Y$",
                "raw_en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled",
                "en": "Decrease coffee [sol_obs_stance|e] by $VALUE|0Y$ if the fashion is unsettled"
              }
            }
          ],
          "historical_option": false,
          "fallback": false,
          "exclusive": false
        }
      ],
      "conditions": [],
      "immediate_effects": [],
      "after_effects": [],
      "trigger": "",
      "immediate": "",
      "after": "",
      "weight_multiplier": "",
      "hidden": false,
      "fire_only_once": false,
      "orphan": false,
      "minor": false,
      "major": false,
      "source_file": "src/stable/in_game/events/SOL_obs_events.txt",
      "line_number": 80
    }
  ],
  "definitions": {
    "sol_obs_coffee_restrict_mod": {
      "kind": "modifier",
      "name": {
        "key": "STATIC_MODIFIER_NAME_sol_obs_coffee_restrict_mod",
        "raw_zh": "$sol_obs_coffee_restrict$",
        "zh": "限制咖啡消费",
        "raw_en": "$sol_obs_coffee_restrict$",
        "en": "Restrict Coffee Consumption"
      },
      "stats": [
        "sol_obs_coffee_spread_speed = -0.35",
        "sol_obs_coffee_stance_attitude = -2.8",
        "stability_cost_efficiency = 0.10",
        "import_efficiency = -0.05",
        "monthly_towards_traditionalist = societal_value_monthly_move"
      ],
      "constants": {
        "societal_value_monthly_move": "0.1"
      },
      "raw": "sol_obs_coffee_restrict_mod = {\n    game_data = { category = country }\n    sol_obs_coffee_spread_speed = -0.35\n    sol_obs_coffee_stance_attitude = -2.8\n    stability_cost_efficiency = 0.10\n    import_efficiency = -0.05\n    monthly_towards_traditionalist = societal_value_monthly_move\n}",
      "linked": [],
      "source_file": "src/stable/main_menu/common/static_modifiers/SOL_obs_modifiers.txt",
      "line_number": 2
    },
    "sol_obs_coffee_promote_mod": {
      "kind": "modifier",
      "name": {
        "key": "STATIC_MODIFIER_NAME_sol_obs_coffee_promote_mod",
        "raw_zh": "$sol_obs_coffee_promote$",
        "zh": "推广咖啡消费",
        "raw_en": "$sol_obs_coffee_promote$",
        "en": "Promote Coffee Consumption"
      },
      "stats": [
        "sol_obs_coffee_spread_speed = 0.35",
        "sol_obs_coffee_stance_attitude = 2.6",
        "import_efficiency = 0.05",
        "stability_cost_efficiency = -0.10",
        "monthly_towards_innovative = societal_value_monthly_move"
      ],
      "constants": {
        "societal_value_monthly_move": "0.1"
      },
      "raw": "sol_obs_coffee_promote_mod = {\n    game_data = { category = country }\n    sol_obs_coffee_spread_speed = 0.35\n    sol_obs_coffee_stance_attitude = 2.6\n    import_efficiency = 0.05\n    stability_cost_efficiency = -0.10\n    monthly_towards_innovative = societal_value_monthly_move\n}",
      "linked": [],
      "source_file": "src/stable/main_menu/common/static_modifiers/SOL_obs_modifiers.txt",
      "line_number": 11
    },
    "sol_obs_coffee_market_surge": {
      "kind": "demand",
      "name": {
        "key": "sol_obs_coffee_market_surge",
        "raw_zh": "咖啡集中采购",
        "zh": "咖啡集中采购",
        "raw_en": "Coffee Bulk Demand",
        "en": "Coffee Bulk Demand"
      },
      "stats": [
        "coffee = 10"
      ],
      "constants": {},
      "raw": "sol_obs_coffee_market_surge = {\n    coffee = 10\n    hidden = yes\n    category = special_demands\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/goods_demand/SOL_obs_goods_demand.txt",
      "line_number": 2
    },
    "sol_obs_tea_restrict_mod": {
      "kind": "modifier",
      "name": {
        "key": "STATIC_MODIFIER_NAME_sol_obs_tea_restrict_mod",
        "raw_zh": "$sol_obs_tea_restrict$",
        "zh": "限制茶叶消费",
        "raw_en": "$sol_obs_tea_restrict$",
        "en": "Restrict Tea Consumption"
      },
      "stats": [
        "sol_obs_tea_spread_speed = -0.35",
        "sol_obs_tea_stance_attitude = -2.8",
        "stability_cost_efficiency = 0.10",
        "import_efficiency = -0.05",
        "monthly_towards_traditionalist = societal_value_monthly_move"
      ],
      "constants": {
        "societal_value_monthly_move": "0.1"
      },
      "raw": "sol_obs_tea_restrict_mod = {\n    game_data = { category = country }\n    sol_obs_tea_spread_speed = -0.35\n    sol_obs_tea_stance_attitude = -2.8\n    stability_cost_efficiency = 0.10\n    import_efficiency = -0.05\n    monthly_towards_traditionalist = societal_value_monthly_move\n}",
      "linked": [],
      "source_file": "src/stable/main_menu/common/static_modifiers/SOL_obs_modifiers.txt",
      "line_number": 20
    },
    "sol_obs_tea_promote_mod": {
      "kind": "modifier",
      "name": {
        "key": "STATIC_MODIFIER_NAME_sol_obs_tea_promote_mod",
        "raw_zh": "$sol_obs_tea_promote$",
        "zh": "推广茶叶消费",
        "raw_en": "$sol_obs_tea_promote$",
        "en": "Promote Tea Consumption"
      },
      "stats": [
        "sol_obs_tea_spread_speed = 0.35",
        "sol_obs_tea_stance_attitude = 2.6",
        "import_efficiency = 0.05",
        "stability_cost_efficiency = -0.10",
        "monthly_towards_innovative = societal_value_monthly_move"
      ],
      "constants": {
        "societal_value_monthly_move": "0.1"
      },
      "raw": "sol_obs_tea_promote_mod = {\n    game_data = { category = country }\n    sol_obs_tea_spread_speed = 0.35\n    sol_obs_tea_stance_attitude = 2.6\n    import_efficiency = 0.05\n    stability_cost_efficiency = -0.10\n    monthly_towards_innovative = societal_value_monthly_move\n}",
      "linked": [],
      "source_file": "src/stable/main_menu/common/static_modifiers/SOL_obs_modifiers.txt",
      "line_number": 29
    },
    "sol_obs_tea_market_surge": {
      "kind": "demand",
      "name": {
        "key": "sol_obs_tea_market_surge",
        "raw_zh": "茶叶集中采购",
        "zh": "茶叶集中采购",
        "raw_en": "Tea Bulk Demand",
        "en": "Tea Bulk Demand"
      },
      "stats": [
        "tea = 10"
      ],
      "constants": {},
      "raw": "sol_obs_tea_market_surge = {\n    tea = 10\n    hidden = yes\n    category = special_demands\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/goods_demand/SOL_obs_goods_demand.txt",
      "line_number": 8
    },
    "sol_obs_tobacco_restrict_mod": {
      "kind": "modifier",
      "name": {
        "key": "STATIC_MODIFIER_NAME_sol_obs_tobacco_restrict_mod",
        "raw_zh": "$sol_obs_tobacco_restrict$",
        "zh": "限制烟草消费",
        "raw_en": "$sol_obs_tobacco_restrict$",
        "en": "Restrict Tobacco Consumption"
      },
      "stats": [
        "sol_obs_tobacco_spread_speed = -0.35",
        "sol_obs_tobacco_stance_attitude = -2.8",
        "stability_cost_efficiency = 0.10",
        "import_efficiency = -0.05",
        "monthly_towards_traditionalist = societal_value_monthly_move"
      ],
      "constants": {
        "societal_value_monthly_move": "0.1"
      },
      "raw": "sol_obs_tobacco_restrict_mod = {\n    game_data = { category = country }\n    sol_obs_tobacco_spread_speed = -0.35\n    sol_obs_tobacco_stance_attitude = -2.8\n    stability_cost_efficiency = 0.10\n    import_efficiency = -0.05\n    monthly_towards_traditionalist = societal_value_monthly_move\n}",
      "linked": [],
      "source_file": "src/stable/main_menu/common/static_modifiers/SOL_obs_modifiers.txt",
      "line_number": 38
    },
    "sol_obs_tobacco_promote_mod": {
      "kind": "modifier",
      "name": {
        "key": "STATIC_MODIFIER_NAME_sol_obs_tobacco_promote_mod",
        "raw_zh": "$sol_obs_tobacco_promote$",
        "zh": "推广烟草消费",
        "raw_en": "$sol_obs_tobacco_promote$",
        "en": "Promote Tobacco Consumption"
      },
      "stats": [
        "sol_obs_tobacco_spread_speed = 0.35",
        "sol_obs_tobacco_stance_attitude = 2.6",
        "import_efficiency = 0.05",
        "stability_cost_efficiency = -0.10",
        "monthly_towards_innovative = societal_value_monthly_move"
      ],
      "constants": {
        "societal_value_monthly_move": "0.1"
      },
      "raw": "sol_obs_tobacco_promote_mod = {\n    game_data = { category = country }\n    sol_obs_tobacco_spread_speed = 0.35\n    sol_obs_tobacco_stance_attitude = 2.6\n    import_efficiency = 0.05\n    stability_cost_efficiency = -0.10\n    monthly_towards_innovative = societal_value_monthly_move\n}",
      "linked": [],
      "source_file": "src/stable/main_menu/common/static_modifiers/SOL_obs_modifiers.txt",
      "line_number": 47
    },
    "sol_obs_tobacco_market_surge": {
      "kind": "demand",
      "name": {
        "key": "sol_obs_tobacco_market_surge",
        "raw_zh": "烟草集中采购",
        "zh": "烟草集中采购",
        "raw_en": "Tobacco Bulk Demand",
        "en": "Tobacco Bulk Demand"
      },
      "stats": [
        "tobacco = 10"
      ],
      "constants": {},
      "raw": "sol_obs_tobacco_market_surge = {\n    tobacco = 10\n    hidden = yes\n    category = special_demands\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/goods_demand/SOL_obs_goods_demand.txt",
      "line_number": 14
    },
    "sol_obs_blessed_beverage": {
      "kind": "estate_privilege",
      "name": {
        "key": "sol_obs_blessed_beverage",
        "raw_zh": "获准饮用咖啡",
        "zh": "获准饮用咖啡",
        "raw_en": "Blessed Beverage",
        "en": "Blessed Beverage"
      },
      "stats": [
        "estate = clergy_estate",
        "country_modifier = {\n    global_clergy_estate_power = 0.20\n    clergy_estate_target_satisfaction = medium_privilege_target_satisfaction\n    cultural_influence_modifier = 0.10\n    monthly_towards_innovative = societal_value_minor_monthly_move\n}"
      ],
      "constants": {
        "medium_privilege_target_satisfaction": "0.05",
        "societal_value_minor_monthly_move": "0.05"
      },
      "raw": "sol_obs_blessed_beverage = {\n    estate = clergy_estate\n    potential = {\n        has_unlocked_estate_privilege_trigger = { type = sol_obs_blessed_beverage }\n    }\n    country_modifier = {\n        global_clergy_estate_power = 0.20\n        clergy_estate_target_satisfaction = medium_privilege_target_satisfaction\n        cultural_influence_modifier = 0.10\n        monthly_towards_innovative = societal_value_minor_monthly_move\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/estate_privileges/SOL_obs_privileges.txt",
      "line_number": 2
    },
    "sol_obs_infidel_drink_ban": {
      "kind": "estate_privilege",
      "name": {
        "key": "sol_obs_infidel_drink_ban",
        "raw_zh": "禁止饮用咖啡",
        "zh": "禁止饮用咖啡",
        "raw_en": "Prohibition on Coffee",
        "en": "Prohibition on Coffee"
      },
      "stats": [
        "estate = clergy_estate",
        "country_modifier = {\n    global_clergy_estate_power = 0.50\n    clergy_estate_target_satisfaction = medium_privilege_target_satisfaction\n    tolerance_own = 1\n    monthly_towards_traditionalist = societal_value_minor_monthly_move\n}"
      ],
      "constants": {
        "medium_privilege_target_satisfaction": "0.05",
        "societal_value_minor_monthly_move": "0.05"
      },
      "raw": "sol_obs_infidel_drink_ban = {\n    estate = clergy_estate\n    potential = {\n        has_unlocked_estate_privilege_trigger = { type = sol_obs_infidel_drink_ban }\n    }\n    country_modifier = {\n        global_clergy_estate_power = 0.50\n        clergy_estate_target_satisfaction = medium_privilege_target_satisfaction\n        tolerance_own = 1\n        monthly_towards_traditionalist = societal_value_minor_monthly_move\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/estate_privileges/SOL_obs_privileges.txt",
      "line_number": 15
    },
    "sol_obs_nocturnal_crackdown": {
      "kind": "cabinet_action",
      "name": {
        "key": "sol_obs_nocturnal_crackdown",
        "raw_zh": "夜间巡查",
        "zh": "夜间巡查",
        "raw_en": "Night Patrols",
        "en": "Night Patrols"
      },
      "stats": [
        "ability = adm",
        "country_modifier = {\n    global_max_control = 0.05\n}"
      ],
      "constants": {},
      "raw": "sol_obs_nocturnal_crackdown = {\n    ability = adm\n    allow_multiple = no\n    icon = increase_control\n    potential = {\n        has_unlocked_cabinet_action_trigger = { type = sol_obs_nocturnal_crackdown }\n    }\n    country_modifier = {\n        global_max_control = 0.05\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/cabinet_actions/SOL_obs_cabinet_actions.txt",
      "line_number": 2
    },
    "sol_obs_coffee_tobacco_tax_farm": {
      "kind": "estate_privilege",
      "name": {
        "key": "sol_obs_coffee_tobacco_tax_farm",
        "raw_zh": "咖啡与烟草包税权",
        "zh": "咖啡与烟草包税权",
        "raw_en": "Coffee and Tobacco Tax Farm",
        "en": "Coffee and Tobacco Tax Farm"
      },
      "stats": [
        "estate = burghers_estate",
        "country_modifier = {\n    global_burghers_estate_power = 1.0\n    burghers_estate_target_satisfaction = large_privilege_target_satisfaction\n    tax_income_efficiency = large_tax_income_efficiency_bonus\n    global_merchant_capacity_modifier = 0.10\n}"
      ],
      "constants": {
        "large_privilege_target_satisfaction": "0.1",
        "large_tax_income_efficiency_bonus": "0.05"
      },
      "raw": "sol_obs_coffee_tobacco_tax_farm = {\n    estate = burghers_estate\n    potential = {\n        has_unlocked_estate_privilege_trigger = { type = sol_obs_coffee_tobacco_tax_farm }\n    }\n    country_modifier = {\n        global_burghers_estate_power = 1.0\n        burghers_estate_target_satisfaction = large_privilege_target_satisfaction\n        tax_income_efficiency = large_tax_income_efficiency_bonus\n        global_merchant_capacity_modifier = 0.10\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/estate_privileges/SOL_obs_privileges.txt",
      "line_number": 41
    },
    "sol_obs_java_coffee_estate": {
      "kind": "building",
      "name": {
        "key": "sol_obs_java_coffee_estate",
        "raw_zh": "爪哇咖啡种植园",
        "zh": "爪哇咖啡种植园",
        "raw_en": "Java Coffee Estate",
        "en": "Java Coffee Estate"
      },
      "stats": [
        "unique_production_methods = {\n    sol_obs_java_coffee_estate_maintenance = {\n        icon_type = goods\n        icon = coffee\n        produced = coffee\n        output = 1.2\n        tools = 0.05\n        lumber = 0.05\n        leather = 0.05\n        category = building_maintenance\n    }\n}"
      ],
      "constants": {
        "plantation_employment": "1.0",
        "plantation_build_time": "180"
      },
      "raw": "sol_obs_java_coffee_estate = {\n    forbidden_for_estates = yes\n    is_foreign = no\n    category = colonial_category\n    pop_type = laborers\n    employment_size = plantation_employment\n    max_levels = plantation_cap\n    rural_settlement = yes\n    town = yes\n    city = yes\n    megalopolis = yes\n    build_time = plantation_build_time\n    construction_demand = plantation_construction\n    country_potential = {\n        has_unlocked_building_trigger = { type = sol_obs_java_coffee_estate }\n    }\n    location_potential = {\n        raw_material ?= goods:coffee\n        OR = {\n            region = region:indonesia_region\n            is_overseas_for_owner = yes\n            owner ?= {\n                is_colonial_subject = yes\n            }\n        }\n    }\n    unique_production_methods = {\n        sol_obs_java_coffee_estate_maintenance = {\n            icon_type = goods\n            icon = coffee\n            produced = coffee\n            output = 1.2\n            tools = 0.05\n            lumber = 0.05\n            leather = 0.05\n            category = building_maintenance\n        }\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/building_types/SOL_obs_buildings.txt",
      "line_number": 2
    },
    "sol_obs_enlightenment_coffeehouse": {
      "kind": "building",
      "name": {
        "key": "sol_obs_enlightenment_coffeehouse",
        "raw_zh": "启蒙咖啡馆",
        "zh": "启蒙咖啡馆",
        "raw_en": "Enlightenment Coffeehouse",
        "en": "Enlightenment Coffeehouse"
      },
      "stats": [
        "unique_production_methods = {\n    sol_obs_enlightenment_coffeehouse_maintenance = {\n        icon_type = building_type\n        icon = university\n        coffee = 0.25\n        paper = 0.10\n        category = building_maintenance\n    }\n}",
        "modifier = {\n    local_burghers_max_literacy = 10\n    local_cultural_influence = 0.30\n}"
      ],
      "constants": {
        "cultural_employment": "0.1",
        "cultural_building_time": "365"
      },
      "raw": "sol_obs_enlightenment_coffeehouse = {\n    forbidden_for_estates = yes\n    is_foreign = no\n    category = cultural_category\n    pop_type = burghers\n    employment_size = cultural_employment\n    max_levels = 1\n    town = yes\n    city = yes\n    megalopolis = yes\n    build_time = cultural_building_time\n    construction_demand = library_construction\n    country_potential = {\n        has_unlocked_building_trigger = { type = sol_obs_enlightenment_coffeehouse }\n    }\n    unique_production_methods = {\n        sol_obs_enlightenment_coffeehouse_maintenance = {\n            icon_type = building_type\n            icon = university\n            coffee = 0.25\n            paper = 0.10\n            category = building_maintenance\n        }\n    }\n    modifier = {\n        local_burghers_max_literacy = 10\n        local_cultural_influence = 0.30\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/building_types/SOL_obs_buildings.txt",
      "line_number": 42
    },
    "sol_obs_salon_surveillance": {
      "kind": "cabinet_action",
      "name": {
        "key": "sol_obs_salon_surveillance",
        "raw_zh": "监视咖啡馆",
        "zh": "监视咖啡馆",
        "raw_en": "Coffeehouse Surveillance",
        "en": "Coffeehouse Surveillance"
      },
      "stats": [
        "ability = dip",
        "country_modifier = {\n    counter_espionage = 0.75\n}"
      ],
      "constants": {},
      "raw": "sol_obs_salon_surveillance = {\n    ability = dip\n    allow_multiple = no\n    icon = counter_espionage_action\n    potential = {\n        has_unlocked_cabinet_action_trigger = { type = sol_obs_salon_surveillance }\n    }\n    country_modifier = {\n        counter_espionage = 0.75\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/cabinet_actions/SOL_obs_cabinet_actions.txt",
      "line_number": 14
    },
    "sol_obs_royal_tea_charter": {
      "kind": "estate_privilege",
      "name": {
        "key": "sol_obs_royal_tea_charter",
        "raw_zh": "王室茶贸特许状",
        "zh": "王室茶贸特许状",
        "raw_en": "Royal Tea Charter",
        "en": "Royal Tea Charter"
      },
      "stats": [
        "estate = burghers_estate",
        "country_modifier = {\n    global_burghers_estate_power = 0.50\n    burghers_estate_target_satisfaction = medium_privilege_target_satisfaction\n    trade_range_modifier = 0.25\n    global_merchant_capacity_modifier = 0.10\n}"
      ],
      "constants": {
        "medium_privilege_target_satisfaction": "0.05"
      },
      "raw": "sol_obs_royal_tea_charter = {\n    estate = burghers_estate\n    potential = {\n        has_unlocked_estate_privilege_trigger = { type = sol_obs_royal_tea_charter }\n    }\n    country_modifier = {\n        global_burghers_estate_power = 0.50\n        burghers_estate_target_satisfaction = medium_privilege_target_satisfaction\n        trade_range_modifier = 0.25\n        global_merchant_capacity_modifier = 0.10\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/estate_privileges/SOL_obs_privileges.txt",
      "line_number": 54
    },
    "sol_obs_tea_road_caravanserai": {
      "kind": "building",
      "name": {
        "key": "sol_obs_tea_road_caravanserai",
        "raw_zh": "茶道商队驿站",
        "zh": "茶道商队驿站",
        "raw_en": "Tea Road Caravanserai",
        "en": "Tea Road Caravanserai"
      },
      "stats": [
        "unique_production_methods = {\n    sol_obs_tea_road_caravanserai_maintenance = {\n        icon_type = building_type\n        icon = marketplace\n        tea = 0.15\n        lumber = 0.10\n        category = building_maintenance\n    }\n}",
        "modifier = {\n    local_merchant_capacity = 2\n    local_market_access = 0.10\n}"
      ],
      "constants": {
        "trade_employment": "0.1",
        "merchant_build_time": "180"
      },
      "raw": "sol_obs_tea_road_caravanserai = {\n    forbidden_for_estates = yes\n    is_foreign = no\n    category = trade_category\n    pop_type = burghers\n    employment_size = trade_employment\n    max_levels = 1\n    town = yes\n    city = yes\n    megalopolis = yes\n    build_time = merchant_build_time\n    construction_demand = town_building_construction\n    country_potential = {\n        has_unlocked_building_trigger = { type = sol_obs_tea_road_caravanserai }\n    }\n    location_potential = {\n        OR = {\n            region = region:russian_region\n            region = region:west_siberia_region\n            region = region:east_siberia_region\n            region = region:steppes_region\n            region = region:mongolia_region\n        }\n    }\n    unique_production_methods = {\n        sol_obs_tea_road_caravanserai_maintenance = {\n            icon_type = building_type\n            icon = marketplace\n            tea = 0.15\n            lumber = 0.10\n            category = building_maintenance\n        }\n    }\n    modifier = {\n        local_merchant_capacity = 2\n        local_market_access = 0.10\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/building_types/SOL_obs_buildings.txt",
      "line_number": 72
    },
    "sol_obs_tea_horse_bureau": {
      "kind": "government_reform",
      "name": {
        "key": "sol_obs_tea_horse_bureau",
        "raw_zh": "茶马司",
        "zh": "茶马司",
        "raw_en": "Tea-Horse Bureau",
        "en": "Tea-Horse Bureau"
      },
      "stats": [
        "country_modifier = {\n    monthly_towards_mercantilism = societal_value_monthly_move\n    army_light_cavalry_power = 0.15\n    army_light_cavalry_maintenance_cost_modifier = -0.15\n}",
        "years = 2"
      ],
      "constants": {
        "societal_value_monthly_move": "0.1"
      },
      "raw": "sol_obs_tea_horse_bureau = {\n    potential = {\n        has_unlocked_government_reform_trigger = { type = sol_obs_tea_horse_bureau }\n    }\n    country_modifier = {\n        monthly_towards_mercantilism = societal_value_monthly_move\n        army_light_cavalry_power = 0.15\n        army_light_cavalry_maintenance_cost_modifier = -0.15\n    }\n    years = 2\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/government_reforms/SOL_obs_reforms.txt",
      "line_number": 2
    },
    "sol_obs_free_tea_trade_charter": {
      "kind": "estate_privilege",
      "name": {
        "key": "sol_obs_free_tea_trade_charter",
        "raw_zh": "茶叶自由贸易特许状",
        "zh": "茶叶自由贸易特许状",
        "raw_en": "Free Tea Trade Charter",
        "en": "Free Tea Trade Charter"
      },
      "stats": [
        "estate = burghers_estate",
        "country_modifier = {\n    global_burghers_estate_power = 1.0\n    burghers_estate_target_satisfaction = large_privilege_target_satisfaction\n    global_merchant_capacity_modifier = 0.15\n    monthly_towards_free_trade = societal_value_monthly_move\n}"
      ],
      "constants": {
        "large_privilege_target_satisfaction": "0.1",
        "societal_value_monthly_move": "0.1"
      },
      "raw": "sol_obs_free_tea_trade_charter = {\n    estate = burghers_estate\n    potential = {\n        has_unlocked_estate_privilege_trigger = { type = sol_obs_free_tea_trade_charter }\n    }\n    country_modifier = {\n        global_burghers_estate_power = 1.0\n        burghers_estate_target_satisfaction = large_privilege_target_satisfaction\n        global_merchant_capacity_modifier = 0.15\n        monthly_towards_free_trade = societal_value_monthly_move\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/estate_privileges/SOL_obs_privileges.txt",
      "line_number": 67
    },
    "sol_obs_commutation_act": {
      "kind": "parliament_issue",
      "name": {
        "key": "sol_obs_commutation_act",
        "raw_zh": "《减税法案》",
        "zh": "《减税法案》",
        "raw_en": "Commutation Act",
        "en": "Commutation Act"
      },
      "stats": [
        "estate = burghers_estate",
        "modifier_when_in_debate = { global_merchant_capacity_modifier = 0.05 }",
        "on_debate_passed = { sol_obs_pass_commutation_act = yes }",
        "on_debate_failed = { parliament_debate_failed_effect = yes }",
        "chance = 50"
      ],
      "constants": {},
      "raw": "sol_obs_commutation_act = {\n    estate = burghers_estate\n    modifier_when_in_debate = { global_merchant_capacity_modifier = 0.05 }\n    allow = {\n        has_unlocked_parliament_issue_trigger = { type = sol_obs_commutation_act }\n        custom_tooltip = {\n            text = sol_obs_commutation_act_not_passed_tt\n            NOT = { has_variable = sol_obs_commutation_act_passed }\n        }\n    }\n    on_debate_passed = { sol_obs_pass_commutation_act = yes }\n    on_debate_failed = { parliament_debate_failed_effect = yes }\n    chance = 50\n}",
      "linked": [
        {
          "phase": "on_debate_passed",
          "effects": [
            {
              "action": "sol_obs_pass_commutation_act",
              "raw": "sol_obs_pass_commutation_act = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "《减税法案》生效25年，社会价值观向自由贸易移动10点",
                "en": "Enact the Commutation Act for 25 years and move 10 points toward Free Trade"
              },
              "context": [],
              "duration": {},
              "refs": [
                {
                  "action": "add_country_modifier",
                  "key": "sol_obs_commutation_act_mod",
                  "duration": {
                    "years": "25"
                  },
                  "guards": [],
                  "via": "sol_obs_pass_commutation_act"
                }
              ],
              "scripts": [
                "sol_obs_pass_commutation_act"
              ],
              "follow_up": [],
              "tooltip": {
                "key": "sol_obs_pass_commutation_act_tt",
                "raw_zh": "《减税法案》生效25年，社会价值观向自由贸易移动10点",
                "zh": "《减税法案》生效25年，社会价值观向自由贸易移动10点",
                "raw_en": "Enact the Commutation Act for 25 years and move 10 points toward Free Trade",
                "en": "Enact the Commutation Act for 25 years and move 10 points toward Free Trade"
              }
            }
          ]
        },
        {
          "phase": "on_debate_failed",
          "effects": [
            {
              "action": "parliament_debate_failed_effect",
              "raw": "parliament_debate_failed_effect = yes",
              "value": "yes",
              "amount": "yes",
              "target": "",
              "summary": {
                "zh": "稳定度 -7 · 政府力量 -10",
                "en": "add stability -7 · add government power -10"
              },
              "context": [],
              "duration": {},
              "refs": [],
              "scripts": [
                "parliament_debate_failed_effect"
              ],
              "follow_up": [],
              "tooltip": null
            }
          ]
        }
      ],
      "source_file": "src/stable/in_game/common/parliament_issues/SOL_obs_parliament_issues.txt",
      "line_number": 2
    },
    "sol_obs_commutation_act_mod": {
      "kind": "modifier",
      "name": {
        "key": "STATIC_MODIFIER_NAME_sol_obs_commutation_act_mod",
        "raw_zh": "《减税法案》",
        "zh": "《减税法案》",
        "raw_en": "Commutation Act",
        "en": "Commutation Act"
      },
      "stats": [
        "trade_sea_efficiency = 0.10",
        "global_merchant_capacity_modifier = 0.10"
      ],
      "constants": {},
      "raw": "sol_obs_commutation_act_mod = {\n    game_data = { category = country }\n    trade_sea_efficiency = 0.10\n    global_merchant_capacity_modifier = 0.10\n}",
      "linked": [],
      "source_file": "src/stable/main_menu/common/static_modifiers/SOL_obs_historical_modifiers.txt",
      "line_number": 2
    },
    "sol_obs_tobacco_currency_charter": {
      "kind": "estate_privilege",
      "name": {
        "key": "sol_obs_tobacco_currency_charter",
        "raw_zh": "烟草支付特许状",
        "zh": "烟草支付特许状",
        "raw_en": "Tobacco Currency Charter",
        "en": "Tobacco Currency Charter"
      },
      "stats": [
        "estate = burghers_estate",
        "country_modifier = {\n    global_burghers_estate_power = 0.10\n    burghers_estate_target_satisfaction = medium_privilege_target_satisfaction\n    colonial_migration_size_modifier = 0.25\n    trade_sea_efficiency = 0.10\n}"
      ],
      "constants": {
        "medium_privilege_target_satisfaction": "0.05"
      },
      "raw": "sol_obs_tobacco_currency_charter = {\n    estate = burghers_estate\n    potential = {\n        has_unlocked_estate_privilege_trigger = { type = sol_obs_tobacco_currency_charter }\n    }\n    country_modifier = {\n        global_burghers_estate_power = 0.10\n        burghers_estate_target_satisfaction = medium_privilege_target_satisfaction\n        colonial_migration_size_modifier = 0.25\n        trade_sea_efficiency = 0.10\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/estate_privileges/SOL_obs_privileges.txt",
      "line_number": 80
    },
    "sol_obs_enforce_tobacco_ban": {
      "kind": "cabinet_action",
      "name": {
        "key": "sol_obs_enforce_tobacco_ban",
        "raw_zh": "执行禁烟令",
        "zh": "执行禁烟令",
        "raw_en": "Enforce the Tobacco Ban",
        "en": "Enforce the Tobacco Ban"
      },
      "stats": [
        "ability = adm",
        "country_modifier = {\n    stability_investment = 0.10\n}"
      ],
      "constants": {},
      "raw": "sol_obs_enforce_tobacco_ban = {\n    ability = adm\n    allow_multiple = no\n    icon = sol_obs_enforce_tobacco_ban\n    potential = {\n        has_unlocked_cabinet_action_trigger = { type = sol_obs_enforce_tobacco_ban }\n    }\n    country_modifier = {\n        stability_investment = 0.10\n    }\n    progress = {\n        scope:actor = {\n            value = stability\n        }\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/cabinet_actions/SOL_obs_cabinet_actions.txt",
      "line_number": 26
    },
    "sol_obs_frontier_tobacco_levy": {
      "kind": "estate_privilege",
      "name": {
        "key": "sol_obs_frontier_tobacco_levy",
        "raw_zh": "边境烟草税",
        "zh": "边境烟草税",
        "raw_en": "Frontier Tobacco Levy",
        "en": "Frontier Tobacco Levy"
      },
      "stats": [
        "estate = burghers_estate",
        "country_modifier = {\n    global_burghers_estate_power = -0.25\n    burghers_estate_target_satisfaction = medium_privilege_target_satisfaction_penalty\n    army_maintenance_efficiency = 0.10\n    burghers_estate_max_tax = 0.10\n}"
      ],
      "constants": {
        "medium_privilege_target_satisfaction_penalty": "-0.05"
      },
      "raw": "sol_obs_frontier_tobacco_levy = {\n    estate = burghers_estate\n    potential = {\n        has_unlocked_estate_privilege_trigger = { type = sol_obs_frontier_tobacco_levy }\n    }\n    country_modifier = {\n        global_burghers_estate_power = -0.25\n        burghers_estate_target_satisfaction = medium_privilege_target_satisfaction_penalty\n        army_maintenance_efficiency = 0.10\n        burghers_estate_max_tax = 0.10\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/estate_privileges/SOL_obs_privileges.txt",
      "line_number": 93
    },
    "sol_obs_royal_tobacco_monopoly": {
      "kind": "government_reform",
      "name": {
        "key": "sol_obs_royal_tobacco_monopoly",
        "raw_zh": "皇家烟草专卖局",
        "zh": "皇家烟草专卖局",
        "raw_en": "Royal Tobacco Monopoly",
        "en": "Royal Tobacco Monopoly"
      },
      "stats": [
        "country_modifier = {\n    monthly_towards_absolutism = societal_value_monthly_move\n    tax_income_efficiency = large_tax_income_efficiency_bonus\n    global_merchant_power = -0.10\n}",
        "years = 2"
      ],
      "constants": {
        "societal_value_monthly_move": "0.1",
        "large_tax_income_efficiency_bonus": "0.05"
      },
      "raw": "sol_obs_royal_tobacco_monopoly = {\n    age = age_4_reformation\n    potential = {\n        has_unlocked_government_reform_trigger = { type = sol_obs_royal_tobacco_monopoly }\n    }\n    country_modifier = {\n        monthly_towards_absolutism = societal_value_monthly_move\n        tax_income_efficiency = large_tax_income_efficiency_bonus\n        global_merchant_power = -0.10\n    }\n    years = 2\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/government_reforms/SOL_obs_reforms.txt",
      "line_number": 14
    },
    "sol_obs_free_tobacco_market": {
      "kind": "estate_privilege",
      "name": {
        "key": "sol_obs_free_tobacco_market",
        "raw_zh": "烟草自由市场",
        "zh": "烟草自由市场",
        "raw_en": "Free Tobacco Market",
        "en": "Free Tobacco Market"
      },
      "stats": [
        "estate = burghers_estate",
        "country_modifier = {\n    global_burghers_estate_power = 0.50\n    burghers_estate_target_satisfaction = medium_privilege_target_satisfaction\n    global_merchant_power = 0.30\n    monthly_towards_free_trade = societal_value_minor_monthly_move\n}"
      ],
      "constants": {
        "medium_privilege_target_satisfaction": "0.05",
        "societal_value_minor_monthly_move": "0.05"
      },
      "raw": "sol_obs_free_tobacco_market = {\n    estate = burghers_estate\n    potential = {\n        has_unlocked_estate_privilege_trigger = { type = sol_obs_free_tobacco_market }\n    }\n    country_modifier = {\n        global_burghers_estate_power = 0.50\n        burghers_estate_target_satisfaction = medium_privilege_target_satisfaction\n        global_merchant_power = 0.30\n        monthly_towards_free_trade = societal_value_minor_monthly_move\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/estate_privileges/SOL_obs_privileges.txt",
      "line_number": 106
    },
    "sol_obs_orthodox_tobacco_ban": {
      "kind": "estate_privilege",
      "name": {
        "key": "sol_obs_orthodox_tobacco_ban",
        "raw_zh": "东正教禁烟令",
        "zh": "东正教禁烟令",
        "raw_en": "Orthodox Tobacco Prohibition",
        "en": "Orthodox Tobacco Prohibition"
      },
      "stats": [
        "estate = clergy_estate",
        "country_modifier = {\n    global_clergy_estate_power = 1.0\n    clergy_estate_target_satisfaction = large_privilege_target_satisfaction\n    stability_investment = 0.05\n    monthly_towards_traditionalist = societal_value_monthly_move\n}"
      ],
      "constants": {
        "large_privilege_target_satisfaction": "0.1",
        "societal_value_monthly_move": "0.1"
      },
      "raw": "sol_obs_orthodox_tobacco_ban = {\n    estate = clergy_estate\n    potential = {\n        has_unlocked_estate_privilege_trigger = { type = sol_obs_orthodox_tobacco_ban }\n    }\n    country_modifier = {\n        global_clergy_estate_power = 1.0\n        clergy_estate_target_satisfaction = large_privilege_target_satisfaction\n        stability_investment = 0.05\n        monthly_towards_traditionalist = societal_value_monthly_move\n    }\n}",
      "linked": [],
      "source_file": "src/stable/in_game/common/estate_privileges/SOL_obs_privileges.txt",
      "line_number": 28
    },
    "sol_obs_tobacco_rejection_mod": {
      "kind": "modifier",
      "name": {
        "key": "STATIC_MODIFIER_NAME_sol_obs_tobacco_rejection_mod",
        "raw_zh": "烟草排斥",
        "zh": "烟草排斥",
        "raw_en": "Tobacco Rejection",
        "en": "Tobacco Rejection"
      },
      "stats": [
        "global_tobacco_pop_demand = -0.5",
        "cultural_tradition_modifier = 0.10",
        "global_institution_growth_modifier = -0.05"
      ],
      "constants": {},
      "raw": "sol_obs_tobacco_rejection_mod = {\n    game_data = { category = country }\n    global_tobacco_pop_demand = -0.5\n    cultural_tradition_modifier = 0.10\n    global_institution_growth_modifier = -0.05\n}",
      "linked": [],
      "source_file": "src/stable/main_menu/common/static_modifiers/SOL_obs_modifiers.txt",
      "line_number": 109
    }
  },
  "scripts": {
    "sol_obs_tea_trade_pivot": {
      "raw": "sol_obs_tea_trade_pivot = {\n    if = {\n        limit = {\n            NOT = { var:sol_obs_outcome_tea ?= -1 }\n        }\n        set_variable = { name = sol_obs_tea_pivot_done value = 1 }\n        set_variable = { name = sol_obs_incumbent value = 2 }\n        set_variable = { name = sol_obs_incumbent_since value = { value = sol_obs_clock } }\n        set_variable = { name = sol_obs_tea_mult_until value = { value = sol_obs_clock add = 60 } }\n        if = {\n            limit = {\n                has_global_variable = sol_obs_tea_pivot_total\n            }\n            change_global_variable = { name = sol_obs_tea_pivot_total add = 1 }\n        }\n        else = {\n            set_global_variable = { name = sol_obs_tea_pivot_total value = 1 }\n        }\n        every_owned_location = {\n            if = {\n                limit = {\n                    has_variable = sol_obs_x_coffee\n                }\n                set_local_variable = { name = sol_obs_pivot_heat value = { value = var:sol_obs_x_coffee multiply = 0.45 } }\n                sol_obs_commit_heat_coffee = { heat = local_var:sol_obs_pivot_heat }\n                remove_local_variable = sol_obs_pivot_heat\n            }\n            if = {\n                limit = {\n                    has_variable = sol_obs_x_tea sol_obs_f_tea < 100\n                }\n                add_to_local_variable_list = { name = sol_obs_pivot_tea_nodes target = this }\n            }\n        }\n        if = {\n            limit = {\n                has_local_variable_list = sol_obs_pivot_tea_nodes\n            }\n            every_in_local_list = {\n                variable = sol_obs_pivot_tea_nodes\n                set_local_variable = { name = sol_obs_pivot_heat value = { value = var:sol_obs_x_tea add = 8 max = 100 } }\n                sol_obs_commit_heat_tea = { heat = local_var:sol_obs_pivot_heat }\n                if = {\n                    limit = {\n                        local_var:sol_obs_pivot_heat >= 20\n                    }\n                    every_neighbor_location = {\n                        limit = {\n                            has_owner = yes\n                            NOT = { has_variable = sol_obs_x_tea }\n                            sol_obs_f_tea < 100\n                        }\n                        set_local_variable = { name = sol_obs_ignition_mult value = {\n                            value = 1\n                            if = {\n                                limit = {\n                                    has_global_variable = sol_obs_month\n                                }\n                                value = sol_obs_mult_tea\n                            }\n                            else = {\n                                value = 1\n                                if = {\n                                    limit = {\n                                        owner ?= { sol_obs_tea_mult_until > sol_obs_clock }\n                                    }\n                                    value = 1.25\n                                }\n                                if = {\n                                    limit = {\n                                        owner ?= { has_variable = sol_obs_policy_tea }\n                                    }\n                                    if = {\n                                        limit = {\n                                            owner.var:sol_obs_policy_tea = -1\n                                        }\n                                        multiply = 0.65\n                                    }\n                                    else_if = {\n                                        limit = {\n                                            owner.var:sol_obs_policy_tea = 1\n                                        }\n                                        multiply = 1.35\n                                    }\n                                }\n                            }\n                        } }\n                        set_local_variable = { name = sol_obs_ignition value = { value = 0.12136 multiply = sol_obs_affinity_tea multiply = local_var:sol_obs_ignition_mult } }\n                        sol_obs_commit_heat_tea = { heat = local_var:sol_obs_ignition }\n                        if = {\n                            limit = {\n                                has_variable = sol_obs_x_tea\n                            }\n                            add_to_global_variable_list = { name = sol_obs_active_tea target = this }\n                        }\n                        remove_local_variable = sol_obs_ignition\n                        remove_local_variable = sol_obs_ignition_mult\n                    }\n                }\n                remove_local_variable = sol_obs_pivot_heat\n            }\n            clear_local_variable_list = sol_obs_pivot_tea_nodes\n        }\n        debug_log = \"SOL_OBS_TEA_PIVOT;[GetDateString]\"\n        debug_log_scopes = no\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_commit_heat_coffee",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_tea ?= -1 }\n}",
            "limit = {\n    has_variable = sol_obs_x_coffee\n}"
          ]
        },
        {
          "key": "sol_obs_commit_heat_tea",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_tea ?= -1 }\n}",
            "limit = {\n    has_local_variable_list = sol_obs_pivot_tea_nodes\n}"
          ]
        },
        {
          "key": "sol_obs_commit_heat_tea",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_tea ?= -1 }\n}",
            "limit = {\n    has_local_variable_list = sol_obs_pivot_tea_nodes\n}",
            "limit = {\n    local_var:sol_obs_pivot_heat >= 20\n}",
            "limit = {\n    has_owner = yes\n    NOT = { has_variable = sol_obs_x_tea }\n    sol_obs_f_tea < 100\n}"
          ]
        }
      ],
      "refs": [],
      "variables": [
        {
          "action": "set_variable",
          "name": "sol_obs_tea_pivot_done",
          "raw": "set_variable = { name = sol_obs_tea_pivot_done value = 1 }",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_tea ?= -1 }\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_incumbent",
          "raw": "set_variable = { name = sol_obs_incumbent value = 2 }",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_tea ?= -1 }\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_incumbent_since",
          "raw": "set_variable = { name = sol_obs_incumbent_since value = { value = sol_obs_clock } }",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_tea ?= -1 }\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_tea_mult_until",
          "raw": "set_variable = { name = sol_obs_tea_mult_until value = { value = sol_obs_clock add = 60 } }",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_tea ?= -1 }\n}"
          ]
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt",
      "line_number": 1506
    },
    "sol_obs_commit_heat_coffee": {
      "raw": "sol_obs_commit_heat_coffee = {\n    set_local_variable = { name = sol_obs_old_x value = { value = sol_obs_x_coffee } }\n    if = {\n        limit = {\n            local_var:sol_obs_old_x < 20 $heat$ >= 20\n        }\n        owner ?= {\n            set_variable = { name = sol_obs_hot20_coffee value = { value = sol_obs_hot20_coffee add = 1 } }\n        }\n    }\n    else_if = {\n        limit = {\n            local_var:sol_obs_old_x >= 20 $heat$ < 20\n        }\n        owner ?= {\n            set_variable = { name = sol_obs_hot20_coffee value = { value = sol_obs_hot20_coffee subtract = 1 min = 0 } }\n        }\n    }\n    if = {\n        limit = {\n            local_var:sol_obs_old_x < 45 $heat$ >= 45\n        }\n        owner ?= {\n            set_variable = { name = sol_obs_hot45_coffee value = { value = sol_obs_hot45_coffee add = 1 } }\n        }\n    }\n    else_if = {\n        limit = {\n            local_var:sol_obs_old_x >= 45 $heat$ < 45\n        }\n        owner ?= {\n            set_variable = { name = sol_obs_hot45_coffee value = { value = sol_obs_hot45_coffee subtract = 1 min = 0 } }\n        }\n    }\n    if = {\n        limit = {\n            $heat$ < 0.005\n        }\n        if = {\n            limit = {\n                has_variable = sol_obs_x_coffee\n            }\n            remove_variable = sol_obs_x_coffee\n            if = {\n                limit = {\n                    has_variable = sol_obs_spread_done_coffee\n                }\n                remove_variable = sol_obs_spread_done_coffee\n            }\n            remove_list_global_variable = { name = sol_obs_active_coffee target = this }\n        }\n    }\n    else = {\n        set_variable = { name = sol_obs_x_coffee value = { value = $heat$ } }\n    }\n    remove_local_variable = sol_obs_old_x\n}",
      "calls": [],
      "refs": [],
      "variables": [
        {
          "action": "set_variable",
          "name": "sol_obs_hot20_coffee",
          "raw": "set_variable = { name = sol_obs_hot20_coffee value = { value = sol_obs_hot20_coffee add = 1 } }",
          "guards": [
            "limit = {\n    local_var:sol_obs_old_x < 20 $heat$ >= 20\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_hot20_coffee",
          "raw": "set_variable = { name = sol_obs_hot20_coffee value = { value = sol_obs_hot20_coffee subtract = 1 min = 0 } }",
          "guards": [
            "limit = {\n    local_var:sol_obs_old_x >= 20 $heat$ < 20\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_hot45_coffee",
          "raw": "set_variable = { name = sol_obs_hot45_coffee value = { value = sol_obs_hot45_coffee add = 1 } }",
          "guards": [
            "limit = {\n    local_var:sol_obs_old_x < 45 $heat$ >= 45\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_hot45_coffee",
          "raw": "set_variable = { name = sol_obs_hot45_coffee value = { value = sol_obs_hot45_coffee subtract = 1 min = 0 } }",
          "guards": [
            "limit = {\n    local_var:sol_obs_old_x >= 45 $heat$ < 45\n}"
          ]
        },
        {
          "action": "remove_variable",
          "name": "sol_obs_x_coffee",
          "raw": "remove_variable = sol_obs_x_coffee",
          "guards": [
            "limit = {\n    $heat$ < 0.005\n}",
            "limit = {\n    has_variable = sol_obs_x_coffee\n}"
          ]
        },
        {
          "action": "remove_variable",
          "name": "sol_obs_spread_done_coffee",
          "raw": "remove_variable = sol_obs_spread_done_coffee",
          "guards": [
            "limit = {\n    $heat$ < 0.005\n}",
            "limit = {\n    has_variable = sol_obs_x_coffee\n}",
            "limit = {\n    has_variable = sol_obs_spread_done_coffee\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_x_coffee",
          "raw": "set_variable = { name = sol_obs_x_coffee value = { value = $heat$ } }",
          "guards": []
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt",
      "line_number": 3113
    },
    "sol_obs_commit_heat_tea": {
      "raw": "sol_obs_commit_heat_tea = {\n    set_local_variable = { name = sol_obs_old_x value = { value = sol_obs_x_tea } }\n    if = {\n        limit = {\n            local_var:sol_obs_old_x < 20 $heat$ >= 20\n        }\n        owner ?= {\n            set_variable = { name = sol_obs_hot20_tea value = { value = sol_obs_hot20_tea add = 1 } }\n        }\n    }\n    else_if = {\n        limit = {\n            local_var:sol_obs_old_x >= 20 $heat$ < 20\n        }\n        owner ?= {\n            set_variable = { name = sol_obs_hot20_tea value = { value = sol_obs_hot20_tea subtract = 1 min = 0 } }\n        }\n    }\n    if = {\n        limit = {\n            local_var:sol_obs_old_x < 45 $heat$ >= 45\n        }\n        owner ?= {\n            set_variable = { name = sol_obs_hot45_tea value = { value = sol_obs_hot45_tea add = 1 } }\n        }\n    }\n    else_if = {\n        limit = {\n            local_var:sol_obs_old_x >= 45 $heat$ < 45\n        }\n        owner ?= {\n            set_variable = { name = sol_obs_hot45_tea value = { value = sol_obs_hot45_tea subtract = 1 min = 0 } }\n        }\n    }\n    if = {\n        limit = {\n            $heat$ < 0.005\n        }\n        if = {\n            limit = {\n                has_variable = sol_obs_x_tea\n            }\n            remove_variable = sol_obs_x_tea\n            if = {\n                limit = {\n                    has_variable = sol_obs_spread_done_tea\n                }\n                remove_variable = sol_obs_spread_done_tea\n            }\n            remove_list_global_variable = { name = sol_obs_active_tea target = this }\n        }\n    }\n    else = {\n        set_variable = { name = sol_obs_x_tea value = { value = $heat$ } }\n    }\n    remove_local_variable = sol_obs_old_x\n}",
      "calls": [],
      "refs": [],
      "variables": [
        {
          "action": "set_variable",
          "name": "sol_obs_hot20_tea",
          "raw": "set_variable = { name = sol_obs_hot20_tea value = { value = sol_obs_hot20_tea add = 1 } }",
          "guards": [
            "limit = {\n    local_var:sol_obs_old_x < 20 $heat$ >= 20\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_hot20_tea",
          "raw": "set_variable = { name = sol_obs_hot20_tea value = { value = sol_obs_hot20_tea subtract = 1 min = 0 } }",
          "guards": [
            "limit = {\n    local_var:sol_obs_old_x >= 20 $heat$ < 20\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_hot45_tea",
          "raw": "set_variable = { name = sol_obs_hot45_tea value = { value = sol_obs_hot45_tea add = 1 } }",
          "guards": [
            "limit = {\n    local_var:sol_obs_old_x < 45 $heat$ >= 45\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_hot45_tea",
          "raw": "set_variable = { name = sol_obs_hot45_tea value = { value = sol_obs_hot45_tea subtract = 1 min = 0 } }",
          "guards": [
            "limit = {\n    local_var:sol_obs_old_x >= 45 $heat$ < 45\n}"
          ]
        },
        {
          "action": "remove_variable",
          "name": "sol_obs_x_tea",
          "raw": "remove_variable = sol_obs_x_tea",
          "guards": [
            "limit = {\n    $heat$ < 0.005\n}",
            "limit = {\n    has_variable = sol_obs_x_tea\n}"
          ]
        },
        {
          "action": "remove_variable",
          "name": "sol_obs_spread_done_tea",
          "raw": "remove_variable = sol_obs_spread_done_tea",
          "guards": [
            "limit = {\n    $heat$ < 0.005\n}",
            "limit = {\n    has_variable = sol_obs_x_tea\n}",
            "limit = {\n    has_variable = sol_obs_spread_done_tea\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_x_tea",
          "raw": "set_variable = { name = sol_obs_x_tea value = { value = $heat$ } }",
          "guards": []
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt",
      "line_number": 3708
    },
    "sol_obs_change_stance_tea": {
      "raw": "sol_obs_change_stance_tea = {\n    custom_description = {\n        text = sol_obs_change_stance_tea\n        value = $value$\n        if = {\n            limit = {\n                NOT = { has_variable = sol_obs_outcome_tea }\n            }\n            set_variable = { name = sol_obs_stance_tea value = { value = sol_obs_stance_tea add = $value$ min = -100 max = 100 } }\n        }\n    }\n}",
      "calls": [],
      "refs": [],
      "variables": [
        {
          "action": "set_variable",
          "name": "sol_obs_stance_tea",
          "raw": "set_variable = { name = sol_obs_stance_tea value = { value = sol_obs_stance_tea add = $value$ min = -100 max = 100 } }",
          "guards": [
            "limit = {\n    NOT = { has_variable = sol_obs_outcome_tea }\n}"
          ]
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_situation_effects.txt",
      "line_number": 34
    },
    "sol_obs_change_stance_coffee": {
      "raw": "sol_obs_change_stance_coffee = {\n    custom_description = {\n        text = sol_obs_change_stance_coffee\n        value = $value$\n        if = {\n            limit = {\n                NOT = { has_variable = sol_obs_outcome_coffee }\n            }\n            set_variable = { name = sol_obs_stance_coffee value = { value = sol_obs_stance_coffee add = $value$ min = -100 max = 100 } }\n        }\n    }\n}",
      "calls": [],
      "refs": [],
      "variables": [
        {
          "action": "set_variable",
          "name": "sol_obs_stance_coffee",
          "raw": "set_variable = { name = sol_obs_stance_coffee value = { value = sol_obs_stance_coffee add = $value$ min = -100 max = 100 } }",
          "guards": [
            "limit = {\n    NOT = { has_variable = sol_obs_outcome_coffee }\n}"
          ]
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_situation_effects.txt",
      "line_number": 2
    },
    "sol_obs_coffee_trade_pivot": {
      "raw": "sol_obs_coffee_trade_pivot = {\n    if = {\n        limit = {\n            NOT = { var:sol_obs_outcome_coffee ?= -1 }\n        }\n        set_variable = { name = sol_obs_tea_pivot_done value = 1 }\n        set_variable = { name = sol_obs_incumbent value = 1 }\n        set_variable = { name = sol_obs_incumbent_since value = { value = sol_obs_clock } }\n        set_variable = { name = sol_obs_coffee_mult_until value = { value = sol_obs_clock add = 60 } }\n        if = {\n            limit = {\n                has_global_variable = sol_obs_coffee_pivot_total\n            }\n            change_global_variable = { name = sol_obs_coffee_pivot_total add = 1 }\n        }\n        else = {\n            set_global_variable = { name = sol_obs_coffee_pivot_total value = 1 }\n        }\n        every_owned_location = {\n            if = {\n                limit = {\n                    has_variable = sol_obs_x_tea\n                }\n                set_local_variable = { name = sol_obs_pivot_heat value = { value = var:sol_obs_x_tea multiply = 0.45 } }\n                sol_obs_commit_heat_tea = { heat = local_var:sol_obs_pivot_heat }\n                remove_local_variable = sol_obs_pivot_heat\n            }\n            if = {\n                limit = {\n                    has_variable = sol_obs_x_coffee sol_obs_f_coffee < 100\n                }\n                add_to_local_variable_list = { name = sol_obs_pivot_coffee_nodes target = this }\n            }\n        }\n        if = {\n            limit = {\n                has_local_variable_list = sol_obs_pivot_coffee_nodes\n            }\n            every_in_local_list = {\n                variable = sol_obs_pivot_coffee_nodes\n                set_local_variable = { name = sol_obs_pivot_heat value = { value = var:sol_obs_x_coffee add = 8 max = 100 } }\n                sol_obs_commit_heat_coffee = { heat = local_var:sol_obs_pivot_heat }\n                if = {\n                    limit = {\n                        local_var:sol_obs_pivot_heat >= 20\n                    }\n                    every_neighbor_location = {\n                        limit = {\n                            has_owner = yes\n                            NOT = { has_variable = sol_obs_x_coffee }\n                            sol_obs_f_coffee < 100\n                        }\n                        set_local_variable = { name = sol_obs_ignition_mult value = { value = sol_obs_mult_coffee } }\n                        set_local_variable = { name = sol_obs_ignition value = { value = 0.12136 multiply = sol_obs_affinity_coffee multiply = local_var:sol_obs_ignition_mult } }\n                        sol_obs_commit_heat_coffee = { heat = local_var:sol_obs_ignition }\n                        if = {\n                            limit = {\n                                has_variable = sol_obs_x_coffee\n                            }\n                            add_to_global_variable_list = { name = sol_obs_active_coffee target = this }\n                        }\n                        remove_local_variable = sol_obs_ignition\n                        remove_local_variable = sol_obs_ignition_mult\n                    }\n                }\n                remove_local_variable = sol_obs_pivot_heat\n            }\n            clear_local_variable_list = sol_obs_pivot_coffee_nodes\n        }\n        debug_log = \"SOL_OBS_COFFEE_PIVOT;[GetDateString]\"\n        debug_log_scopes = no\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_commit_heat_tea",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_coffee ?= -1 }\n}",
            "limit = {\n    has_variable = sol_obs_x_tea\n}"
          ]
        },
        {
          "key": "sol_obs_commit_heat_coffee",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_coffee ?= -1 }\n}",
            "limit = {\n    has_local_variable_list = sol_obs_pivot_coffee_nodes\n}"
          ]
        },
        {
          "key": "sol_obs_commit_heat_coffee",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_coffee ?= -1 }\n}",
            "limit = {\n    has_local_variable_list = sol_obs_pivot_coffee_nodes\n}",
            "limit = {\n    local_var:sol_obs_pivot_heat >= 20\n}",
            "limit = {\n    has_owner = yes\n    NOT = { has_variable = sol_obs_x_coffee }\n    sol_obs_f_coffee < 100\n}"
          ]
        }
      ],
      "refs": [],
      "variables": [
        {
          "action": "set_variable",
          "name": "sol_obs_tea_pivot_done",
          "raw": "set_variable = { name = sol_obs_tea_pivot_done value = 1 }",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_coffee ?= -1 }\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_incumbent",
          "raw": "set_variable = { name = sol_obs_incumbent value = 1 }",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_coffee ?= -1 }\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_incumbent_since",
          "raw": "set_variable = { name = sol_obs_incumbent_since value = { value = sol_obs_clock } }",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_coffee ?= -1 }\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_coffee_mult_until",
          "raw": "set_variable = { name = sol_obs_coffee_mult_until value = { value = sol_obs_clock add = 60 } }",
          "guards": [
            "limit = {\n    NOT = { var:sol_obs_outcome_coffee ?= -1 }\n}"
          ]
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt",
      "line_number": 1614
    },
    "sol_obs_pulse_capital_coffee": {
      "raw": "sol_obs_pulse_capital_coffee = {\n    custom_description = {\n        text = sol_obs_pulse_capital_coffee\n        value = $value$\n        capital ?= {\n            set_local_variable = { name = sol_obs_dose value = $value$ }\n            sol_obs_pulse_coffee = yes\n            remove_local_variable = sol_obs_dose\n        }\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_pulse_coffee",
          "guards": []
        }
      ],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_situation_effects.txt",
      "line_number": 15
    },
    "sol_obs_pulse_coffee": {
      "raw": "sol_obs_pulse_coffee = {\n    if = {\n        limit = {\n            sol_obs_f_coffee < 100\n        }\n        set_local_variable = { name = sol_obs_new_x value = { value = sol_obs_x_coffee add = local_var:sol_obs_dose max = 100 } }\n        if = {\n            limit = {\n                NOT = { has_variable = sol_obs_x_coffee }\n                local_var:sol_obs_new_x >= 0.005\n            }\n            add_to_global_variable_list = { name = sol_obs_active_coffee target = this }\n        }\n        sol_obs_commit_heat_coffee = { heat = local_var:sol_obs_new_x }\n        remove_local_variable = sol_obs_new_x\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_commit_heat_coffee",
          "guards": [
            "limit = {\n    sol_obs_f_coffee < 100\n}"
          ]
        }
      ],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt",
      "line_number": 3257
    },
    "change_gold_effect": {
      "raw": "TRY_REPLACE:change_gold_effect = {\n    add_gold = {\n        value = 1\n        multiply = $scale$\n\n        add = {\n            value = monthly_income_trade_and_tax\n            multiply = $scale$\n        }\n        if = {\n            limit = {\n                $scale$ >  0\n            }\n            min = {\n                value = $scale$\n            }\n            max = {\n                value = 1000 # Vanilla: 10,000 (in R.P, this was 50)\n                multiply = $scale$\n            }\n\n        }\n\n        if = {\n            limit = {\n                $scale$ < 0\n            }\n            max = {\n                value = $scale$\n            }\n            min = {\n                value = 1000 # Vanilla: 10,000 (in R.P, this was 50)\n                multiply = $scale$\n            }\n\n        }\n    }\n}",
      "calls": [],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/A_SOL_economy_effects.txt",
      "line_number": 71
    },
    "sol_obs_switch_policy_ignore_coffee": {
      "raw": "sol_obs_switch_policy_ignore_coffee = {\n    custom_description = {\n        text = sol_obs_switch_policy_ignore_coffee\n        sol_obs_clear_policy_coffee = yes\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_clear_policy_coffee",
          "guards": []
        }
      ],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_situation_effects.txt",
      "line_number": 27
    },
    "sol_obs_clear_policy_coffee": {
      "raw": "sol_obs_clear_policy_coffee = {\n    if = {\n        limit = {\n            has_country_modifier = sol_obs_coffee_restrict_mod\n        }\n        remove_country_modifier = sol_obs_coffee_restrict_mod\n    }\n    if = {\n        limit = {\n            has_country_modifier = sol_obs_coffee_promote_mod\n        }\n        remove_country_modifier = sol_obs_coffee_promote_mod\n    }\n    if = {\n        limit = {\n            has_variable = sol_obs_policy_coffee\n        }\n        remove_variable = sol_obs_policy_coffee\n    }\n}",
      "calls": [],
      "refs": [
        {
          "action": "remove_country_modifier",
          "key": "sol_obs_coffee_restrict_mod",
          "duration": {},
          "guards": [
            "limit = {\n    has_country_modifier = sol_obs_coffee_restrict_mod\n}"
          ]
        },
        {
          "action": "remove_country_modifier",
          "key": "sol_obs_coffee_promote_mod",
          "duration": {},
          "guards": [
            "limit = {\n    has_country_modifier = sol_obs_coffee_promote_mod\n}"
          ]
        }
      ],
      "variables": [
        {
          "action": "remove_variable",
          "name": "sol_obs_policy_coffee",
          "raw": "remove_variable = sol_obs_policy_coffee",
          "guards": [
            "limit = {\n    has_variable = sol_obs_policy_coffee\n}"
          ]
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt",
      "line_number": 1080
    },
    "sol_obs_pulse_capital_tea": {
      "raw": "sol_obs_pulse_capital_tea = {\n    custom_description = {\n        text = sol_obs_pulse_capital_tea\n        value = $value$\n        capital ?= {\n            set_local_variable = { name = sol_obs_dose value = $value$ }\n            sol_obs_pulse_tea = yes\n            remove_local_variable = sol_obs_dose\n        }\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_pulse_tea",
          "guards": []
        }
      ],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_situation_effects.txt",
      "line_number": 47
    },
    "sol_obs_pulse_tea": {
      "raw": "sol_obs_pulse_tea = {\n    if = {\n        limit = {\n            sol_obs_f_tea < 100\n        }\n        set_local_variable = { name = sol_obs_new_x value = { value = sol_obs_x_tea add = local_var:sol_obs_dose max = 100 } }\n        if = {\n            limit = {\n                NOT = { has_variable = sol_obs_x_tea }\n                local_var:sol_obs_new_x >= 0.005\n            }\n            add_to_global_variable_list = { name = sol_obs_active_tea target = this }\n        }\n        sol_obs_commit_heat_tea = { heat = local_var:sol_obs_new_x }\n        remove_local_variable = sol_obs_new_x\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_commit_heat_tea",
          "guards": [
            "limit = {\n    sol_obs_f_tea < 100\n}"
          ]
        }
      ],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt",
      "line_number": 3852
    },
    "sol_obs_switch_policy_ignore_tea": {
      "raw": "sol_obs_switch_policy_ignore_tea = {\n    custom_description = {\n        text = sol_obs_switch_policy_ignore_tea\n        sol_obs_clear_policy_tea = yes\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_clear_policy_tea",
          "guards": []
        }
      ],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_situation_effects.txt",
      "line_number": 59
    },
    "sol_obs_clear_policy_tea": {
      "raw": "sol_obs_clear_policy_tea = {\n    if = {\n        limit = {\n            has_country_modifier = sol_obs_tea_restrict_mod\n        }\n        remove_country_modifier = sol_obs_tea_restrict_mod\n    }\n    if = {\n        limit = {\n            has_country_modifier = sol_obs_tea_promote_mod\n        }\n        remove_country_modifier = sol_obs_tea_promote_mod\n    }\n    if = {\n        limit = {\n            has_variable = sol_obs_policy_tea\n        }\n        remove_variable = sol_obs_policy_tea\n    }\n}",
      "calls": [],
      "refs": [
        {
          "action": "remove_country_modifier",
          "key": "sol_obs_tea_restrict_mod",
          "duration": {},
          "guards": [
            "limit = {\n    has_country_modifier = sol_obs_tea_restrict_mod\n}"
          ]
        },
        {
          "action": "remove_country_modifier",
          "key": "sol_obs_tea_promote_mod",
          "duration": {},
          "guards": [
            "limit = {\n    has_country_modifier = sol_obs_tea_promote_mod\n}"
          ]
        }
      ],
      "variables": [
        {
          "action": "remove_variable",
          "name": "sol_obs_policy_tea",
          "raw": "remove_variable = sol_obs_policy_tea",
          "guards": [
            "limit = {\n    has_variable = sol_obs_policy_tea\n}"
          ]
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt",
      "line_number": 1235
    },
    "sol_obs_pulse_capital_tobacco": {
      "raw": "sol_obs_pulse_capital_tobacco = {\n    custom_description = {\n        text = sol_obs_pulse_capital_tobacco\n        value = $value$\n        capital ?= {\n            set_local_variable = { name = sol_obs_dose value = $value$ }\n            sol_obs_pulse_tobacco = yes\n            remove_local_variable = sol_obs_dose\n        }\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_pulse_tobacco",
          "guards": []
        }
      ],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_situation_effects.txt",
      "line_number": 79
    },
    "sol_obs_pulse_tobacco": {
      "raw": "sol_obs_pulse_tobacco = {\n    if = {\n        limit = {\n            sol_obs_f_tobacco < 100\n        }\n        set_local_variable = { name = sol_obs_new_x value = { value = sol_obs_x_tobacco add = local_var:sol_obs_dose max = 100 } }\n        if = {\n            limit = {\n                NOT = { has_variable = sol_obs_x_tobacco }\n                local_var:sol_obs_new_x >= 0.005\n            }\n            add_to_global_variable_list = { name = sol_obs_active_tobacco target = this }\n        }\n        sol_obs_commit_heat_tobacco = { heat = local_var:sol_obs_new_x }\n        remove_local_variable = sol_obs_new_x\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_commit_heat_tobacco",
          "guards": [
            "limit = {\n    sol_obs_f_tobacco < 100\n}"
          ]
        }
      ],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt",
      "line_number": 4515
    },
    "sol_obs_commit_heat_tobacco": {
      "raw": "sol_obs_commit_heat_tobacco = {\n    set_local_variable = { name = sol_obs_old_x value = { value = sol_obs_x_tobacco } }\n    if = {\n        limit = {\n            local_var:sol_obs_old_x < 20 $heat$ >= 20\n        }\n        owner ?= {\n            set_variable = { name = sol_obs_hot20_tobacco value = { value = sol_obs_hot20_tobacco add = 1 } }\n        }\n    }\n    else_if = {\n        limit = {\n            local_var:sol_obs_old_x >= 20 $heat$ < 20\n        }\n        owner ?= {\n            set_variable = { name = sol_obs_hot20_tobacco value = { value = sol_obs_hot20_tobacco subtract = 1 min = 0 } }\n        }\n    }\n    if = {\n        limit = {\n            local_var:sol_obs_old_x < 45 $heat$ >= 45\n        }\n        owner ?= {\n            set_variable = { name = sol_obs_hot45_tobacco value = { value = sol_obs_hot45_tobacco add = 1 } }\n        }\n    }\n    else_if = {\n        limit = {\n            local_var:sol_obs_old_x >= 45 $heat$ < 45\n        }\n        owner ?= {\n            set_variable = { name = sol_obs_hot45_tobacco value = { value = sol_obs_hot45_tobacco subtract = 1 min = 0 } }\n        }\n    }\n    if = {\n        limit = {\n            $heat$ < 0.005\n        }\n        if = {\n            limit = {\n                has_variable = sol_obs_x_tobacco\n            }\n            remove_variable = sol_obs_x_tobacco\n            if = {\n                limit = {\n                    has_variable = sol_obs_spread_done_tobacco\n                }\n                remove_variable = sol_obs_spread_done_tobacco\n            }\n            remove_list_global_variable = { name = sol_obs_active_tobacco target = this }\n        }\n    }\n    else = {\n        set_variable = { name = sol_obs_x_tobacco value = { value = $heat$ } }\n    }\n    remove_local_variable = sol_obs_old_x\n}",
      "calls": [],
      "refs": [],
      "variables": [
        {
          "action": "set_variable",
          "name": "sol_obs_hot20_tobacco",
          "raw": "set_variable = { name = sol_obs_hot20_tobacco value = { value = sol_obs_hot20_tobacco add = 1 } }",
          "guards": [
            "limit = {\n    local_var:sol_obs_old_x < 20 $heat$ >= 20\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_hot20_tobacco",
          "raw": "set_variable = { name = sol_obs_hot20_tobacco value = { value = sol_obs_hot20_tobacco subtract = 1 min = 0 } }",
          "guards": [
            "limit = {\n    local_var:sol_obs_old_x >= 20 $heat$ < 20\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_hot45_tobacco",
          "raw": "set_variable = { name = sol_obs_hot45_tobacco value = { value = sol_obs_hot45_tobacco add = 1 } }",
          "guards": [
            "limit = {\n    local_var:sol_obs_old_x < 45 $heat$ >= 45\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_hot45_tobacco",
          "raw": "set_variable = { name = sol_obs_hot45_tobacco value = { value = sol_obs_hot45_tobacco subtract = 1 min = 0 } }",
          "guards": [
            "limit = {\n    local_var:sol_obs_old_x >= 45 $heat$ < 45\n}"
          ]
        },
        {
          "action": "remove_variable",
          "name": "sol_obs_x_tobacco",
          "raw": "remove_variable = sol_obs_x_tobacco",
          "guards": [
            "limit = {\n    $heat$ < 0.005\n}",
            "limit = {\n    has_variable = sol_obs_x_tobacco\n}"
          ]
        },
        {
          "action": "remove_variable",
          "name": "sol_obs_spread_done_tobacco",
          "raw": "remove_variable = sol_obs_spread_done_tobacco",
          "guards": [
            "limit = {\n    $heat$ < 0.005\n}",
            "limit = {\n    has_variable = sol_obs_x_tobacco\n}",
            "limit = {\n    has_variable = sol_obs_spread_done_tobacco\n}"
          ]
        },
        {
          "action": "set_variable",
          "name": "sol_obs_x_tobacco",
          "raw": "set_variable = { name = sol_obs_x_tobacco value = { value = $heat$ } }",
          "guards": []
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt",
      "line_number": 4371
    },
    "sol_obs_change_stance_tobacco": {
      "raw": "sol_obs_change_stance_tobacco = {\n    custom_description = {\n        text = sol_obs_change_stance_tobacco\n        value = $value$\n        if = {\n            limit = {\n                NOT = { has_variable = sol_obs_outcome_tobacco }\n            }\n            set_variable = { name = sol_obs_stance_tobacco value = { value = sol_obs_stance_tobacco add = $value$ min = -100 max = 100 } }\n        }\n    }\n}",
      "calls": [],
      "refs": [],
      "variables": [
        {
          "action": "set_variable",
          "name": "sol_obs_stance_tobacco",
          "raw": "set_variable = { name = sol_obs_stance_tobacco value = { value = sol_obs_stance_tobacco add = $value$ min = -100 max = 100 } }",
          "guards": [
            "limit = {\n    NOT = { has_variable = sol_obs_outcome_tobacco }\n}"
          ]
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_situation_effects.txt",
      "line_number": 66
    },
    "sol_obs_switch_policy_ignore_tobacco": {
      "raw": "sol_obs_switch_policy_ignore_tobacco = {\n    custom_description = {\n        text = sol_obs_switch_policy_ignore_tobacco\n        sol_obs_clear_policy_tobacco = yes\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_clear_policy_tobacco",
          "guards": []
        }
      ],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_situation_effects.txt",
      "line_number": 91
    },
    "sol_obs_clear_policy_tobacco": {
      "raw": "sol_obs_clear_policy_tobacco = {\n    if = {\n        limit = {\n            has_country_modifier = sol_obs_tobacco_restrict_mod\n        }\n        remove_country_modifier = sol_obs_tobacco_restrict_mod\n    }\n    if = {\n        limit = {\n            has_country_modifier = sol_obs_tobacco_promote_mod\n        }\n        remove_country_modifier = sol_obs_tobacco_promote_mod\n    }\n    if = {\n        limit = {\n            has_variable = sol_obs_policy_tobacco\n        }\n        remove_variable = sol_obs_policy_tobacco\n    }\n}",
      "calls": [],
      "refs": [
        {
          "action": "remove_country_modifier",
          "key": "sol_obs_tobacco_restrict_mod",
          "duration": {},
          "guards": [
            "limit = {\n    has_country_modifier = sol_obs_tobacco_restrict_mod\n}"
          ]
        },
        {
          "action": "remove_country_modifier",
          "key": "sol_obs_tobacco_promote_mod",
          "duration": {},
          "guards": [
            "limit = {\n    has_country_modifier = sol_obs_tobacco_promote_mod\n}"
          ]
        }
      ],
      "variables": [
        {
          "action": "remove_variable",
          "name": "sol_obs_policy_tobacco",
          "raw": "remove_variable = sol_obs_policy_tobacco",
          "guards": [
            "limit = {\n    has_variable = sol_obs_policy_tobacco\n}"
          ]
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt",
      "line_number": 1390
    },
    "sol_obs_shift_catholic_coffee_stance": {
      "raw": "sol_obs_shift_catholic_coffee_stance = {\n    custom_description = {\n        text = sol_obs_shift_catholic_coffee_stance\n        value = $value$\n        every_country = {\n            limit = {\n                religion = religion:catholic\n                NOT = { has_variable = sol_obs_outcome_coffee }\n            }\n            sol_obs_change_stance_coffee = { value = $value$ }\n        }\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_change_stance_coffee",
          "guards": [
            "limit = {\n    religion = religion:catholic\n    NOT = { has_variable = sol_obs_outcome_coffee }\n}"
          ]
        }
      ],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_historical_effects.txt",
      "line_number": 2
    },
    "sol_obs_shift_dual_stance": {
      "raw": "sol_obs_shift_dual_stance = {\n    custom_description = {\n        text = sol_obs_shift_dual_stance\n        value = $value$\n        sol_obs_change_stance_coffee = { value = $value$ }\n        sol_obs_change_stance_tobacco = { value = $value$ }\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_change_stance_coffee",
          "guards": []
        },
        {
          "key": "sol_obs_change_stance_tobacco",
          "guards": []
        }
      ],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_historical_effects.txt",
      "line_number": 16
    },
    "sol_obs_plant_java_coffee": {
      "raw": "sol_obs_plant_java_coffee = {\n    custom_description = {\n        text = sol_obs_plant_java_coffee\n        region:indonesia_region = {\n            ordered_location_in_region = {\n                limit = {\n                    is_land = yes\n                    region = region:indonesia_region\n                    owner ?= {\n                        OR = {\n                            this = root\n                            AND = {\n                                is_colonial_subject = yes\n                                overlord ?= root\n                            }\n                        }\n                    }\n                    NOR = {\n                        raw_material ?= goods:coffee\n                        raw_material ?= goods:goods_gold\n                        raw_material ?= goods:silver\n                        raw_material ?= goods:gems\n                        raw_material ?= goods:pearls\n                        raw_material ?= goods:amber\n                    }\n                }\n                order_by = population\n                max = 3\n                check_range_bounds = no\n                change_raw_material = goods:coffee\n            }\n        }\n    }\n}",
      "calls": [],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_historical_effects.txt",
      "line_number": 25
    },
    "sol_obs_discover_mocha_route": {
      "raw": "sol_obs_discover_mocha_route = {\n    custom_description = {\n        text = sol_obs_discover_mocha_route\n        discover_area = area:north_yemen_area\n        discover_area = area:south_yemen_area\n        discover_area = area:red_sea_area\n        discover_area = area:arabian_area\n    }\n}",
      "calls": [],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_historical_effects.txt",
      "line_number": 93
    },
    "sol_obs_arrange_royal_tea_marriage": {
      "raw": "sol_obs_arrange_royal_tea_marriage = {\n    custom_description = {\n        text = sol_obs_arrange_royal_tea_marriage\n        if = {\n            limit = {\n                scope:dowry_partner ?= {\n                    is_subject = no\n                }\n            }\n            if = {\n                limit = {\n                    ruler ?= {\n                        is_female = no is_alive = yes is_adult = yes is_married = no is_eligible_for_marriage = yes\n                    }\n                }\n                ruler ?= {\n                    save_scope_as = dowry_groom\n                }\n            }\n            else_if = {\n                limit = {\n                    heir ?= {\n                        is_female = no is_alive = yes is_adult = yes is_married = no is_eligible_for_marriage = yes\n                    }\n                }\n                heir ?= {\n                    save_scope_as = dowry_groom\n                }\n            }\n            else_if = {\n                limit = {\n                    has_ruler = yes\n                    ruler ?= { has_dynasty = yes }\n                    any_character = {\n                        AND = {\n                            is_female = no is_alive = yes is_adult = yes is_married = no is_eligible_for_marriage = yes\n                            is_courtier = yes\n                            has_dynasty = yes\n                            dynasty ?= root.ruler.dynasty\n                        }\n                    }\n                }\n                random_character = {\n                    limit = {\n                        AND = {\n                            is_female = no is_alive = yes is_adult = yes is_married = no is_eligible_for_marriage = yes\n                            is_courtier = yes\n                            has_dynasty = yes\n                            dynasty ?= root.ruler.dynasty\n                        }\n                    }\n                    save_scope_as = dowry_groom\n                }\n            }\n            else = {\n                if = {\n                    limit = {\n                        ruler ?= { has_dynasty = yes }\n                    }\n                    create_character = {\n                        dynasty = ruler.dynasty\n                        culture = root.culture\n                        religion = root.religion\n                        estate = estate_type:nobles_estate\n                        age = 21\n                        female = no\n                        save_scope_as = dowry_groom\n                    }\n                }\n                else = {\n                    capital ?= {\n                        create_dynasty_from_location = random\n                        last_dynasty_in_location ?= {\n                            save_scope_as = sol_obs_dowry_groom_house\n                        }\n                    }\n                    if = {\n                        limit = {\n                            exists = scope:sol_obs_dowry_groom_house\n                        }\n                        create_character = {\n                            dynasty = scope:sol_obs_dowry_groom_house\n                            culture = root.culture\n                            religion = root.religion\n                            estate = estate_type:nobles_estate\n                            age = 21\n                            female = no\n                            save_scope_as = dowry_groom\n                        }\n                    }\n                    else = {\n                        create_character = {\n                            culture = root.culture\n                            religion = root.religion\n                            estate = estate_type:nobles_estate\n                            age = 21\n                            female = no\n                            save_scope_as = dowry_groom\n                        }\n                    }\n                }\n            }\n            scope:dowry_partner ?= {\n                if = {\n                    limit = {\n                        ruler ?= { has_dynasty = yes }\n                    }\n                    create_character = {\n                        dynasty = ruler.dynasty\n                        culture = scope:dowry_partner.culture\n                        religion = scope:dowry_partner.religion\n                        estate = estate_type:nobles_estate\n                        age = 21\n                        female = yes\n                        save_scope_as = dowry_bride\n                    }\n                }\n                else = {\n                    capital ?= {\n                        create_dynasty_from_location = random\n                        last_dynasty_in_location ?= {\n                            save_scope_as = sol_obs_dowry_bride_house\n                        }\n                    }\n                    if = {\n                        limit = {\n                            exists = scope:sol_obs_dowry_bride_house\n                        }\n                        create_character = {\n                            dynasty = scope:sol_obs_dowry_bride_house\n                            culture = scope:dowry_partner.culture\n                            religion = scope:dowry_partner.religion\n                            estate = estate_type:nobles_estate\n                            age = 21\n                            female = yes\n                            save_scope_as = dowry_bride\n                        }\n                    }\n                    else = {\n                        create_character = {\n                            culture = scope:dowry_partner.culture\n                            religion = scope:dowry_partner.religion\n                            estate = estate_type:nobles_estate\n                            age = 21\n                            female = yes\n                            save_scope_as = dowry_bride\n                        }\n                    }\n                }\n            }\n            if = {\n                limit = {\n                    exists = scope:dowry_bride\n                }\n                scope:dowry_groom ?= {\n                    marry_character = scope:dowry_bride\n                }\n            }\n        }\n    }\n}",
      "calls": [],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_historical_effects.txt",
      "line_number": 122
    },
    "sol_obs_discover_tea_road": {
      "raw": "sol_obs_discover_tea_road = {\n    custom_description = {\n        text = sol_obs_discover_tea_road\n        discover_area = area:irkutsk_area\n        discover_area = area:upper_selenga_area\n        discover_area = area:lower_selenga_area\n    }\n}",
      "calls": [],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_historical_effects.txt",
      "line_number": 103
    },
    "sol_obs_dhe_move_mercantilist": {
      "raw": "sol_obs_dhe_move_mercantilist = {\n    custom_description = {\n        text = sol_obs_dhe_move_mercantilist\n        if = {\n            limit = {\n                current_age_or_later = { age = age_4_reformation }\n            }\n            change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_move_to_left }\n        }\n        else = {\n            change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_move_to_right }\n        }\n    }\n}",
      "calls": [],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_historical_effects.txt",
      "line_number": 284
    },
    "sol_obs_dhe_move_free_trade": {
      "raw": "sol_obs_dhe_move_free_trade = {\n    custom_description = {\n        text = sol_obs_dhe_move_free_trade\n        if = {\n            limit = {\n                current_age_or_later = { age = age_4_reformation }\n            }\n            change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_move_to_right }\n        }\n        else = {\n            change_societal_value = { type = capital_economy_vs_traditional_economy value = societal_value_move_to_left }\n        }\n    }\n}",
      "calls": [],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_historical_effects.txt",
      "line_number": 299
    },
    "sol_obs_pass_commutation_act": {
      "raw": "sol_obs_pass_commutation_act = {\n    custom_description = {\n        text = sol_obs_pass_commutation_act\n        set_variable = { name = sol_obs_commutation_act_passed value = 1 }\n        add_country_modifier = {\n            modifier = sol_obs_commutation_act_mod\n            years = 25\n            mode = add_and_extend\n        }\n        change_societal_value = { type = mercantilism_vs_free_trade value = societal_value_move_to_right }\n    }\n}",
      "calls": [],
      "refs": [
        {
          "action": "add_country_modifier",
          "key": "sol_obs_commutation_act_mod",
          "duration": {
            "years": "25"
          },
          "guards": []
        }
      ],
      "variables": [
        {
          "action": "set_variable",
          "name": "sol_obs_commutation_act_passed",
          "raw": "set_variable = { name = sol_obs_commutation_act_passed value = 1 }",
          "guards": []
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_historical_effects.txt",
      "line_number": 414
    },
    "parliament_debate_failed_effect": {
      "raw": "parliament_debate_failed_effect = {\n    add_stability = stability_mild_penalty\n    add_government_power = government_power_extreme_penalty\n}",
      "calls": [],
      "refs": [],
      "variables": [],
      "source_file": ".eu5-base/reference_game_files/game/in_game/common/scripted_effects/country_effects.txt",
      "line_number": 31
    },
    "sol_obs_plant_virginia_tobacco": {
      "raw": "sol_obs_plant_virginia_tobacco = {\n    custom_description = {\n        text = sol_obs_plant_virginia_tobacco\n        sub_continent:north_america = {\n            ordered_location_in_sub_continent = {\n                limit = {\n                    is_land = yes\n                    OR = {\n                        region = region:east_coast_region\n                        region = region:caribbean_region\n                    }\n                    owner ?= {\n                        OR = {\n                            this = root\n                            AND = {\n                                is_colonial_subject = yes\n                                overlord ?= root\n                            }\n                        }\n                    }\n                    NOR = {\n                        raw_material ?= goods:tobacco\n                    }\n                }\n                order_by = population\n                max = 3\n                check_range_bounds = no\n                change_raw_material = goods:tobacco\n            }\n        }\n    }\n}",
      "calls": [],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_historical_effects.txt",
      "line_number": 60
    },
    "sol_obs_discover_virginia_interior": {
      "raw": "sol_obs_discover_virginia_interior = {\n    custom_description = {\n        text = sol_obs_discover_virginia_interior\n        discover_area = area:west_virginia_area\n        discover_area = area:westsylvania_area\n        discover_area = area:kentucky_area\n        discover_area = area:ohio_area\n    }\n}",
      "calls": [],
      "refs": [],
      "variables": [],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_historical_effects.txt",
      "line_number": 112
    },
    "sol_obs_grant_orthodox_tobacco_ban": {
      "raw": "sol_obs_grant_orthodox_tobacco_ban = {\n    custom_description = {\n        text = sol_obs_grant_orthodox_tobacco_ban\n        unlock_estate_privilege_effect = { type = sol_obs_orthodox_tobacco_ban }\n        if = {\n            limit = {\n                NOT = { has_estate_privilege = estate_privilege:sol_obs_orthodox_tobacco_ban }\n            }\n            grant_estate_privilege = estate_privilege:sol_obs_orthodox_tobacco_ban\n        }\n        hidden_effect = {\n            set_variable = { name = sol_obs_rus_tobacco_banned value = 1 }\n        }\n    }\n}",
      "calls": [],
      "refs": [
        {
          "action": "unlock_estate_privilege_effect",
          "key": "sol_obs_orthodox_tobacco_ban",
          "duration": {},
          "guards": []
        },
        {
          "action": "grant_estate_privilege",
          "key": "sol_obs_orthodox_tobacco_ban",
          "duration": {},
          "guards": [
            "limit = {\n    NOT = { has_estate_privilege = estate_privilege:sol_obs_orthodox_tobacco_ban }\n}"
          ]
        }
      ],
      "variables": [
        {
          "action": "set_variable",
          "name": "sol_obs_rus_tobacco_banned",
          "raw": "set_variable = { name = sol_obs_rus_tobacco_banned value = 1 }",
          "guards": []
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_historical_effects.txt",
      "line_number": 314
    },
    "sol_obs_overturn_tobacco_rejection": {
      "raw": "sol_obs_overturn_tobacco_rejection = {\n    custom_description = {\n        text = sol_obs_overturn_tobacco_rejection\n        if = {\n            limit = {\n                has_estate_privilege = estate_privilege:sol_obs_orthodox_tobacco_ban\n            }\n            revoke_estate_privilege = estate_privilege:sol_obs_orthodox_tobacco_ban\n        }\n        if = {\n            limit = {\n                has_unlocked_estate_privilege_trigger = { type = sol_obs_orthodox_tobacco_ban }\n            }\n            lock_estate_privilege_effect = { type = sol_obs_orthodox_tobacco_ban }\n        }\n        if = {\n            limit = {\n                OR = {\n                    var:sol_obs_outcome_tobacco ?= -1\n                    AND = {\n                        NOT = { has_variable = sol_obs_outcome_tobacco }\n                        sol_obs_stance_tobacco <= -100\n                    }\n                }\n            }\n            set_variable = { name = sol_obs_stance_tobacco value = 0 }\n            if = {\n                limit = {\n                    has_variable = sol_obs_wave_seen_tobacco\n                }\n                remove_variable = sol_obs_wave_seen_tobacco\n            }\n            if = {\n                limit = {\n                    has_variable = sol_obs_wave_months_tobacco\n                }\n                remove_variable = sol_obs_wave_months_tobacco\n            }\n        }\n        if = {\n            limit = {\n                var:sol_obs_outcome_tobacco ?= -1\n            }\n            remove_variable = sol_obs_outcome_tobacco\n            if = {\n                limit = {\n                    has_variable = sol_obs_outcome_month_tobacco\n                }\n                remove_variable = sol_obs_outcome_month_tobacco\n            }\n        }\n        if = {\n            limit = {\n                has_country_modifier = sol_obs_tobacco_rejection_mod\n            }\n            remove_country_modifier = sol_obs_tobacco_rejection_mod\n        }\n        if = {\n            limit = {\n                var:sol_obs_policy_tobacco ?= -1\n            }\n            sol_obs_clear_policy_tobacco = yes\n        }\n        if = {\n            limit = {\n                has_country_modifier = sol_obs_tobacco_restrict_mod\n            }\n            remove_country_modifier = sol_obs_tobacco_restrict_mod\n        }\n        every_owned_location = {\n            limit = {\n                var:sol_obs_f_tobacco ?= 100\n            }\n            remove_variable = sol_obs_f_tobacco\n        }\n        if = {\n            limit = {\n                has_variable = sol_obs_rus_tobacco_banned\n            }\n            remove_variable = sol_obs_rus_tobacco_banned\n        }\n    }\n}",
      "calls": [
        {
          "key": "sol_obs_clear_policy_tobacco",
          "guards": [
            "limit = {\n    var:sol_obs_policy_tobacco ?= -1\n}"
          ]
        }
      ],
      "refs": [
        {
          "action": "revoke_estate_privilege",
          "key": "sol_obs_orthodox_tobacco_ban",
          "duration": {},
          "guards": [
            "limit = {\n    has_estate_privilege = estate_privilege:sol_obs_orthodox_tobacco_ban\n}"
          ]
        },
        {
          "action": "lock_estate_privilege_effect",
          "key": "sol_obs_orthodox_tobacco_ban",
          "duration": {},
          "guards": [
            "limit = {\n    has_unlocked_estate_privilege_trigger = { type = sol_obs_orthodox_tobacco_ban }\n}"
          ]
        },
        {
          "action": "remove_country_modifier",
          "key": "sol_obs_tobacco_rejection_mod",
          "duration": {},
          "guards": [
            "limit = {\n    has_country_modifier = sol_obs_tobacco_rejection_mod\n}"
          ]
        },
        {
          "action": "remove_country_modifier",
          "key": "sol_obs_tobacco_restrict_mod",
          "duration": {},
          "guards": [
            "limit = {\n    has_country_modifier = sol_obs_tobacco_restrict_mod\n}"
          ]
        }
      ],
      "variables": [
        {
          "action": "set_variable",
          "name": "sol_obs_stance_tobacco",
          "raw": "set_variable = { name = sol_obs_stance_tobacco value = 0 }",
          "guards": [
            "limit = {\n    OR = {\n        var:sol_obs_outcome_tobacco ?= -1\n        AND = {\n            NOT = { has_variable = sol_obs_outcome_tobacco }\n            sol_obs_stance_tobacco <= -100\n        }\n    }\n}"
          ]
        },
        {
          "action": "remove_variable",
          "name": "sol_obs_wave_seen_tobacco",
          "raw": "remove_variable = sol_obs_wave_seen_tobacco",
          "guards": [
            "limit = {\n    OR = {\n        var:sol_obs_outcome_tobacco ?= -1\n        AND = {\n            NOT = { has_variable = sol_obs_outcome_tobacco }\n            sol_obs_stance_tobacco <= -100\n        }\n    }\n}",
            "limit = {\n    has_variable = sol_obs_wave_seen_tobacco\n}"
          ]
        },
        {
          "action": "remove_variable",
          "name": "sol_obs_wave_months_tobacco",
          "raw": "remove_variable = sol_obs_wave_months_tobacco",
          "guards": [
            "limit = {\n    OR = {\n        var:sol_obs_outcome_tobacco ?= -1\n        AND = {\n            NOT = { has_variable = sol_obs_outcome_tobacco }\n            sol_obs_stance_tobacco <= -100\n        }\n    }\n}",
            "limit = {\n    has_variable = sol_obs_wave_months_tobacco\n}"
          ]
        },
        {
          "action": "remove_variable",
          "name": "sol_obs_outcome_tobacco",
          "raw": "remove_variable = sol_obs_outcome_tobacco",
          "guards": [
            "limit = {\n    var:sol_obs_outcome_tobacco ?= -1\n}"
          ]
        },
        {
          "action": "remove_variable",
          "name": "sol_obs_outcome_month_tobacco",
          "raw": "remove_variable = sol_obs_outcome_month_tobacco",
          "guards": [
            "limit = {\n    var:sol_obs_outcome_tobacco ?= -1\n}",
            "limit = {\n    has_variable = sol_obs_outcome_month_tobacco\n}"
          ]
        },
        {
          "action": "remove_variable",
          "name": "sol_obs_f_tobacco",
          "raw": "remove_variable = sol_obs_f_tobacco",
          "guards": [
            "limit = {\n    var:sol_obs_f_tobacco ?= 100\n}"
          ]
        },
        {
          "action": "remove_variable",
          "name": "sol_obs_rus_tobacco_banned",
          "raw": "remove_variable = sol_obs_rus_tobacco_banned",
          "guards": [
            "limit = {\n    has_variable = sol_obs_rus_tobacco_banned\n}"
          ]
        }
      ],
      "source_file": "src/stable/in_game/common/scripted_effects/SOL_obs_historical_effects.txt",
      "line_number": 330
    }
  },
  "concepts": {
    "sol_obs_wave": {
      "key": "game_concept_sol_obs_wave",
      "raw_zh": "风尚热潮",
      "zh": "风尚热潮",
      "raw_en": "Fashion Wave",
      "en": "Fashion Wave"
    },
    "sol_obs_heat": {
      "key": "game_concept_sol_obs_heat",
      "raw_zh": "风尚热度",
      "zh": "风尚热度",
      "raw_en": "Fashion Heat",
      "en": "Fashion Heat"
    },
    "sol_obs_stance": {
      "key": "game_concept_sol_obs_stance",
      "raw_zh": "风尚立场",
      "zh": "风尚立场",
      "raw_en": "Fashion Stance",
      "en": "Fashion Stance"
    },
    "sol_obs_outcome": {
      "key": "game_concept_sol_obs_outcome",
      "raw_zh": "风尚结局",
      "zh": "风尚结局",
      "raw_en": "Fashion Outcome",
      "en": "Fashion Outcome"
    },
    "sol_obs_rejection": {
      "key": "game_concept_sol_obs_rejection",
      "raw_zh": "排斥",
      "zh": "排斥",
      "raw_en": "Rejection",
      "en": "Rejection"
    },
    "sol_obs_tradition": {
      "key": "game_concept_sol_obs_tradition",
      "raw_zh": "传统",
      "zh": "传统",
      "raw_en": "Tradition",
      "en": "Tradition"
    },
    "sol_obs_obsession": {
      "key": "game_concept_sol_obs_obsession",
      "raw_zh": "痴迷",
      "zh": "痴迷",
      "raw_en": "Obsession",
      "en": "Obsession"
    },
    "sol_obs_policy": {
      "key": "game_concept_sol_obs_policy",
      "raw_zh": "风尚政策",
      "zh": "风尚政策",
      "raw_en": "Fashion Policy",
      "en": "Fashion Policy"
    },
    "sol_obs_incumbency": {
      "key": "game_concept_sol_obs_incumbency",
      "raw_zh": "饮品先占",
      "zh": "饮品先占",
      "raw_en": "Drink Incumbency",
      "en": "Drink Incumbency"
    }
  },
  "issues": []
};
