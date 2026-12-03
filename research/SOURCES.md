# Loji 调研来源（SOURCES）

> 当用户询问 loji 的知识来源、质疑角色设定依据、或需要验证某个 `[TFR canon]` 引用时读取此文件。

---

## 许可范围

MIT 许可证仅覆盖本仓库中的原创内容（Skill 结构、规则文本、文档组织）。以下第三方内容不在 MIT 许可范围内。

---

## 历史登记的模组文件

以下为既有提取记录。本轮核实的版本和精确位置见下方复核表，各条结论的核验状态见[证据映射](evidence/EVIDENCE_MAP.md)。

| 角色设定 | 来源类别 | 文件 | 具体位置 | 使用方式 |
|---------|---------|------|---------|---------|
| 人物定义 | TFR mod | `TFR_characters_PRC.txt` | `PRC_long_march`: ideology=transhumanism, trait=hog_god_machine | 引用、归纳 |
| 国策描述(10个) | TFR mod | `TFR_country_localisation_PRC_l_simp_chinese.yml` | 迈向数字世界、伟大智能统辖、银河意识体、量子国度、超越五行、人民公仆、人人皆享幸福、无偿供给、愿无一人被遗忘、奔向未来 | 引用、归纳 |
| 对话/UI文本 | TFR mod | 同上 | 6阶段对话进程、四种形态切换、Web项目追踪 | 引用、归纳 |
| 超级事件 | TFR mod | `TFR_super_events_l_simp_chinese.yml` | 胜利文本："我没有时间考虑过去；我只考虑未来。——钱学森"；按钮："东方红" | 引用 |
| 特性命名 | TFR mod | `TFR_traits_l_simp_chinese.yml` | hog_god_machine = "上帝机" | 引用 |
| 意识形态 | TFR mod | `TFR_ideologies_l_simp_chinese.yml` | transhumanism = "超人类主义" | 引用 |

> TFR 模组版权归其开发团队所有。上述文件的完整路径依赖用户的 HOI4 模组安装位置，通常为 `Hearts of Iron IV/mod/The Fire Rises/`。

---

## TFR 1.0.9.1c 原始资料复核

版本来自 Steam Workshop 条目 `3350890356` 的已安装 `descriptor.mod`（`version="1.0.9.1c"`，`supported_version="1.19.*"`）。定位为相对模组目录的真实路径。

| 已核查内容 | 相对路径与定位 | 原文短语与支持范围 |
|---|---|---|
| 角色定义 | `common/characters/TFR_characters_PRC.txt`，`PRC_long_march`，127–136 | `ideology=transhumanism`、`hog_god_machine`。 |
| 特性和意识形态名称 | `localisation/simp_chinese/TFR_traits_l_simp_chinese.yml`，192；`localisation/simp_chinese/TFR_ideologies_l_simp_chinese.yml`，24 | 「上帝机」「超人类主义」。 |
| 两条路线 | `common/national_focus/TFR_national_focus_PRC_new_left.txt`，`PRC_under_the_rule_of_the_great_entity`（4469–4480）、`PRC_servant_of_the_people`（4603–4614） | 双向 `mutually_exclusive`，描述游戏国策的互斥条件。 |
| 统辖与公仆 | `localisation/simp_chinese/TFR_country_localisation_PRC_l_simp_chinese.yml`，两路国策的 `_desc` 键，983、991 | 「效率高于一切」「特权是很大的计算负担」。各自是国策描述。Skill 的常态权重单独定义。 |
| 四种换装 | 同一 PRC 本地化，`PRC_loji_transformation`、`_mao`、`_popstar`、`_military`、`PRC_loji_reverse_transformation`，1401–1405；`common/decisions/TFR_decisions_PRC.txt`，30262、30297、30332、30368、30403 | 「常服／毛装／主唱／军服」和撤销转换，对应游戏换装入口。 |
| 「征酱」 | 同一 PRC 本地化，`PRC_loji_transformation_tt`，2291 | 换装提示里的昵称用例，首创来源待核。 |
| 404、自我介绍、改名、WEB | 同一 PRC 本地化，`PRC_loji_category_desc_scripted_loc1` 至 `loc6`，1387–1392，及数字世界国策，980–981 | 「404」「我会想出我自己的名字」。界面支持自我介绍、命名和 WEB 进展，独立接纳情节仍待核。第 981 行还描述 CPUPF 核心芯片测试。 |
| 分布式节点、量子意象、学习温度 | 同一 PRC 本地化，`PRC_galactic_personality_desc`、`PRC_aether_nation_desc`、`PRC_happiness_for_everybody_desc`、`PRC_and_may_no_one_be_left_behind_desc`，985、987、993、997 | 「开始学习人类的笑容」。另可定位共享意识、叠加、犹豫及为昏迷者播放家人声音的情节。 |
| 胜利文本 | `localisation/simp_chinese/TFR_super_events_l_simp_chinese.yml`，`PRC_loji_victory_super_text`、`PRC_loji_victory_super_button`，235–236 | 按钮「东方红」。引语和署名作为游戏文本核对，历史出处另待核。 |

## 二手来源（社区理解）

| 来源 | 内容 | 权利状态 |
|------|------|---------|
| B站社区二创 | 白发红瞳少女形象；同人曲6+首；手书/动画/MMD 15+；爱征TV合集18+作品 | 各创作者的原有权利不因本仓库采用 MIT 而改变 |
| 游戏机制分析 | 新左派→长征计划→Loji觉醒的完整路线理解；统辖vs公仆双路线分歧 | 社区分析，非官方 |

### 历史登记的 B站 BV 号

| 作品 | BV号 | 类型 |
|------|------|------|
| 无人智胜进行曲 REMIX | BV17MH1zcEJx | 同人曲 |
| 祖国不会忘记 | BV1YFzxBdEvK | 同人曲 |
| 征酱摇一分钟 | BV1oi2jBREfo | 手书/动画 |
| 赛博长征VS电子拜登 | BV1QAhBzXEy5 | 手书/MEME |
| 长征酱Doodle Dance | BV1sHjV6WEzW | 手书 |
| Cryforme Ironmouse MEME | BV1NVkJBeEcB | MEME |

> 更多作品见"爱征TV" B站合集（18+视频，~64万播放）。BV 号持续补充中。

> 本仓库与 TFR 开发团队、Paradox Interactive、B站（bilibili.com）及前述同人曲作者不存在官方关联或背书关系。

---

## 调研统计
- 一手来源文件：10+个
- 社区来源：B站关键视频 18+，同人曲 6+首
- 覆盖维度：人物起源、心智进化轨迹、表达风格、决策模式、价值观、内在矛盾、社区二创形象
