# 市场晚负峰与君士坦丁堡桥接

2026-11-14。用户指出Bosphorus/Constantinople市场退潮可能截断向Tarnovo的传播。本轮先查真实图/旧证据、再做条件桥对照，最后仅一档全局晚负曲线full；不加市场调度、热龄/覆盖状态、地区特判或硬编码历史日期，不改D/up/q。最佳checkpoint7bee0159/tag不动、不自动提交。结果见[67](67_Late_Bridge_Full_Trial.md)。

## 实际地理与旧数据边界

真实边uskudar6774↔constantinople16862均属市场11(centerConstantinople)，不是市场边界。真实选定路径继续silivri→corlu→malgara→kirklareli→elhovo16850→hiambouli16807(m11)→sliven16827(m10)→tryavna16812→tarnovo16826(m10)。BYZ/BUL行政跨界不等于市场跨界。替代真边含hiambouli/lardeja/boruy→sliven/kran，不把一条图路当唯一传播谱系。

旧C96：m11首负2565=1550-10时xM98.384/N147(有主299点仅49.2%)，负I−1.502。西侧kirklareli/elhovo只在2568=1551-01年度首次观测hot；hiambouli同帧x约19.124(<20)、f8bit≈0，随后2580约10.808、2592为0。m11在2604仍x91.31但I−6.953，早端衰退压力远强于J=.18。16条m11→m10边界源在早期年度帧均无持续hot，但不能排除年间短触20；不是完整月度阻断证明。

m10在这时N/x/I都0，非接收市场负门控。它后来确实热过：整体1702-01达到20，Tarnovo中心年度首hot在(1759-01,1760-01]，不能说从未传入。Constantinople首次记录2149=1516-02含ownership+28入口，不把首次传播简单叙述成纯东岸跨海峡。

## 条件桥因果证据

[probe代码](../../../tools/obsession_sim/constantinople_bridge_probe.py)、[四个基线条件](experiments/market_late_bridge/bridge_probe_evidence.json)、[late结果](experiments/market_late_bridge/late_bridge_evidence.json)分别保存scope。11实际图诱导节点，原资格/私人reaction/H.7/FIFO；receiverHiambouli初19.124来自年度量化观测而非直设20，下游0是明确fixture初态，私人f0是该观测bin内条件值，不伪装原月序。

固定暴露组：外部边界供体Elhovo在月初固定28共108月、之后0，两组sender资格均精确108。C96下Hiambouli只6个月hot，Sliven峰.755从未到6/20，下游不通；去负后Sliven79月到6/109到20，Tryavna218到20，Tarnovo327到20并长时hot。它隔离接收端/后继热寿命负压，条件下负项足以截断。

同初态组：不固定供体，只有同一次初始脉冲，供体寿命内生。C96 Elhovo资格102月，去负585月；不能把不同实际暴露称为相同。它包含共享负项提前耗尽供体这条路径。

late固定暴露组1200真实月：Hiambouli连续hot201月，Sliven109/Tryavna218/Tarnovo327到20且持续数百月；下游最终raw x0，Hiambouli末微弱.000496不是hot，不夸称所有raw强度归零。均无额外市场push。以上是给定旧市场月曲线/真实边/有限供体的条件反事实，不是旧全世界唯一因果或新full预测。

## 唯一全局曲线

z=xM/100，E0=96 z²(1−z)，L=29524.5 z4(1−z)8（峰1/3），t=clip((z−.2)/.1,0,1)，w=t²(3−2t)，E=(1−w)min(E0,L)+wL。正输出仍.20 max(Δ,0)，负输出为−E*q，q仍min(1,max(−Δ,0)/.01)。

E0与L各自≤128/9，凸组合仍同峰限；z≤.2时w0，所以E=min(E0,L)≤E0，xM<20绝不强化低尾；z≥.3采用L，负峰后移到1/3。曲线连续，smoothstep过渡；min交点只要求连续，不声称处处解析光滑。Δ→0、平台/冷停0，无永久−f罚或新状态。

固定旧m11月轨迹上，基础负|I|≥.18从2565延到2684、≥1到2716、≥4到2744；2604新压约−.000066而旧−6.953。给新到前沿真实时间窗口，非保证新世界，因为改曲线会反馈改变N/贸易等。旧648多项式单用会强化低态，未采用。

## 观察/门禁/正式执行

纯BridgeObserver只记录11个选定真实节点，不调U/队列/RNG；原方法每次只调用一次。保存reaction前后x/f、serve前后x、sender资格、owner/market/接收资格/B/F、实际market/adj/连续source与accepted注入、actual any-hot witness。注入聚合可能在private reaction前后发生，不全称reaction前；witness是实际被选合格邻点，不是唯一因果父节点。

111门禁通过，含旧全模式精确归档回归、全域峰/低态不强化/quiet、late桥、observer on/off模型/U/队列指纹一致、真实新enum完整出口和NumPy metadata。当前probe有npz惰性加载反复解压的性能问题，本轮证据冻结未改；后续维护可预加载数组，不与当前身份混改。

- run：`tmp/obsession_market_late_full_20261114`，R/S/seed0、6000月、fit-only。
- runtime：`6e63013f99a6d201247fcabe52deee830e6bc393576d861bbbdbe60d6c196281`。
- [配置](experiments/market_late_bridge/candidate_config.json)、[协议](experiments/market_late_bridge/full_protocol.json)、[门禁](experiments/market_late_bridge/preflight_validation.json)。

full同时保留原first I<0/120–240月指标，另报|I|≥.18和累计负量的实质起点；这些仅诊断不是新门控。优先交真实桥热图/actual witness/source，旧C96桥地点只annual点，不插值。完整50表与三城月度退潮/再热仍比较，主代理只open_in_codex，queued不算可见播放。
