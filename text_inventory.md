# Text Inventory

## Cards

| ID | Scene | English name | English text | Chinese placeholder |
| --- | --- | --- | --- | --- |
| card1.png | Deck / hand / reward | Rough Draft | Deal 10 DMG. | 粗糙草稿：造成 10 点伤害。 |
| card2.png | Deck / hand / reward | Basic Layout | Gain 8 Shield. | 基础布局：获得 8 点护盾。 |
| card3.png | Deck / hand / reward | Quick Skim | Draw 2 cards. | 快速略读：抽 2 张牌。 |
| card4.png | Reward | Advance Outline | Gain 2 Energy next turn. | 提前列纲：下回合获得 2 点精力。 |
| card5.png | Deck / hand / reward | Espresso Shot | Lose 10 HP. Gain 2 Energy. | 浓缩咖啡：失去 10 点生命。获得 2 点精力。 |
| card6.png | Reward | Logical Loop | Deal DMG equal to your Shield. | 逻辑循环：造成等同于你当前护盾的伤害。 |
| card7.png | Reward | Plagiarism Check | Gain 5 Thorns (Reflect DMG). | 查重检测：获得 5 点荆棘（反伤）。 |
| card8.png | Reward | Full Citations | Gain Shield equal to 30% of your HP. | 完整引用：获得等同于当前生命值 30% 的护盾。 |
| card9.png | Reward | Midnight Deletion | Lose half your HP! Deal 40 DMG. | 午夜删除：失去一半生命！造成 40 点伤害。 |
| card10.png | Reward | DDL Countdown | Deal 10 + missing HP / 10 DMG. | DDL 倒计时：造成 10 + 已损失生命值 / 10 的伤害。 |
| card11.png | Reward | Final Push | Panic shield! Gain 999 Shield this turn. Set HP to 1. | 最终冲刺：本回合获得 999 点护盾，并把 HP 变为 1。 |
| card12.png | Generated status | Garbage Draft | Unplayable. Absolute garbage. | 废稿：无法打出。彻底的废稿。 |
| card13.png | Reward | Word Count Padding | Deal 17 DMG. Add 2 Garbage Drafts to hand. | 字数填充：造成 17 点伤害。将 2 张废稿加入手牌。 |
| card14.png | Reward | Logic Refactoring | Exhaust all Garbage Drafts. Gain 7 Shield & draw 1 per card. | 逻辑重构：消耗所有废稿。每张获得 7 护盾并抽 1 张牌。 |
| card15.png | Reward | Final Thesis | Deal 25 DMG per Garbage Draft in hand. Exhaust them. | 最终论文：手牌中每张废稿造成 25 点伤害，并消耗它们。 |

## Monsters

| ID | Encounter scene | English name | English trait | Chinese placeholder |
| --- | --- | --- | --- | --- |
| mob_bug | Regular combat, single | Syntax Error | No special trait. A basic bug that attacks or defends. | 无特殊特性。基础怪物，会攻击或防御。 |
| mob_mosquito | Regular combat, always three | Anopheles_Bug.exe | Blood Drain: heals for HP damage dealt. If its attack is fully blocked by Shield, it takes 10 backlash damage. | 吸血：根据造成的生命伤害回血。若攻击被护盾完全挡住，则受到 10 点反噬伤害。 |
| mob_slacker | Regular combat, single | Loafing_Process.pid | Alternates turns: one turn is completely immune and does not attack, the next turn hits for 20 damage. | 交替行动：一回合完全免疫且不攻击，下一回合造成 20 点伤害。 |
| mob_internet | Regular combat, single | Ethernet_Overload | Network Retry: the first card played against it each turn is cast twice. | 网络重试：每回合第一张打向它的牌会施放两次。 |
| boss_final | Boss combat, single | COMP9001_Final_Boss.exe | Final boss. Uses heavier attacks and occasional buffs. | 最终 Boss。会使用更重的攻击，并偶尔强化。 |
| mob_placeholder | Elite placeholder | Unimplemented_Enemy.tmp | Placeholder enemy. This encounter has not been designed yet. | 占位敌人。这个遭遇还没有设计。 |

Memory Leak has been removed from encounter generation.

## mis.glasses Dialogue Bubbles

Note: character name is now `mis.glasses` / 眼镜小姐.

| Scene / trigger | English | Chinese placeholder |
| --- | --- | --- |
| After loading, before first combat reward | Oh! You're here. Your DDL is in {days} days. I'm your AI assistant, mis.glasses. Are you ready to start chasing this due? | 哦！你来啦，距离你的 DDL 还有 {days} 天。我是你的 AI 助手 mis.glasses，你准备好开始赶 due 了吗？ |
| Combat reward appears after victory | Another task down. {days} days until the final. | 又完成一个任务。距离 final 还有 {days} 天。 |
| End turn with unused Focus | Unused Focus recovered 5 stress. | 剩余精力让压力恢复了 5 点。 |
| Event room | Hey, let's enjoy coffee together! Stress relieved by 20. | hey，让我们一起享用咖啡！（压力缓解20点） |
| Chest room | I found some archived resources. Pick one card. | 我找到了一些存档资源。选一张牌吧。 |
| Play.exe buff consumes next card | Your next card fizzled out! | 你的下一张牌失效了！ |
| Unlucky attack adds status | Unlucky slipped a Garbage Draft into your hand. | Unlucky 往你的手牌里塞了一张废稿。 |
| Play.exe uses buff | Play.exe is distracting you. Your next card will fail. | Play.exe 正在干扰你。你的下一张牌会失效。 |
| Homelander flees | Oh, that coward ran away. | 哦，那个胆小鬼逃跑了 |
| Combat starts | Let's tackle this task together. I've got your back! | 我们一起处理这个任务。我会帮你的！ |
| Draw pile empty, discard reshuffle | Wait, let me organize your notes! (Shuffling...) | 等一下，我整理一下你的笔记！（洗牌中） |
| Mosquito attack fully blocked | Shield Blocked! Mosquito suffers backlash! | 护盾挡住了！蚊子受到反噬！ |
| Mosquito deals HP damage | Glug... Mosquito drained our energy! | 咕噜……蚊子吸走了我们的精力！ |
| Player dies | System failure... We'll do better next time. | 系统失败……下次我们会做得更好。 |
| End turn with no hand cards | No cards to play? Stay focused! | 没牌可出了？保持专注！ |
| Monster defends | Shields up! You can't break my focus! | 护盾启动！别想打断我的专注！ |
| Low stress turn reset | Low stress! (+1 Energy) | 压力较低！（+1 精力） |
| Slacker enters immune turn | I'm gonna slack off now~ | 我要开始摸鱼了～ |
| Slacker enters attack turn | Time to push commits! Prepare yourself! | 该推提交了！准备好！ |
| Tried to play Status card | I can't play this right now... | 现在不能打出这张牌…… |
| Internet first-target card retry | Network Retry! Double Cast!! | 网络重试！双重施放！！ |
| Midnight Deletion played | Deleted everything! Sacrificed HP! | 全部删除！牺牲生命值！ |
| Final Thesis played | Thesis detonated! Burned {count} drafts! | 论文引爆！烧掉 {count} 份草稿！ |
| Attack into Slacker immune turn | He's slacking off... Damage Immune! | 它正在摸鱼……伤害免疫！ |
| Attack absorbed by monster Shield | Armor scratched! No real damage! | 只刮到了护甲！没有实际伤害！ |
| Attack breaks monster Shield | Armor broken!! | 护甲破裂！！ |
| Stress passive, 70-89 stress | Stress {stress}%: Adrenaline! (+{value} Shield) | 压力 {stress}%：肾上腺素！（+{value} 护盾） |
| Stress passive, 90-99 stress | Stress {stress}%: Panic Focus! (Draw 1 card) | 压力 {stress}%：恐慌专注！（抽 1 张牌） |
| Plagiarism Check played | Plagiarism check active! Thorns up! | 查重启动！荆棘提升！ |
| Final Push played | FINAL PUSH!! 999 SHIELD!! | 最终冲刺！！999 护盾！！ |
| End turn, default enemy dialogue | Let me review your project architecture... | 让我检查一下你的项目架构…… |
| End turn, lead enemy Heavy_Attack | This draft is completely off-topic! REDO IT BEFORE MIDNIGHT!! | 这份草稿完全跑题！午夜前重写！！ |
| End turn, lead enemy Attack | Pay attention to your syntax errors here. | 注意这里的语法错误。 |
| End turn, lead enemy Defend | According to Section 4.2 of the USYD Academic Handbook... | 根据 USYD 学术手册第 4.2 条…… |
