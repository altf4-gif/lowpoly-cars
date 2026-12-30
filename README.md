# Low-poly машины (chamfered low-poly, Blender)

Единая коллекция low-poly моделей машин в стиле «chamfered low-poly»: плоские фаски,
реальный свет (Sun + холодный World, AgX Medium High Contrast, EEVEE), ортокамера
3/4 сверху (az=-45°, el=33°), кадр 1200×800, оливковый фон `#5C8249` с полосой `#628651`.

## Модели

| Модель | Скрипт | Рендер | Экспорт | Описание |
|---|---|---|---|---|
| Hyundai Solaris (полицейский седан) v6 | `lowpoly_solaris_v6.py` | `render_v6.png` | `export_solaris_game.py` → `solaris_v6.*` | белый седан: чёрные капот/корма, белая середина, POLICE / INTERCEPTOR / 911 |
| Ford Police Interceptor Utility (SUV) v7 | `lowpoly_police_suv_v7.py` | `render_v7.png` | `export_police_suv_game.py` → `police_suv_v7.*` | чёрный SUV: белая полоса, POLICE / INTERCEPTOR / 911, кенгурятник, LED в решётке; на крыше багажник с крупным серым рупором-громкоговорителем на кронштейне (раструб вперёд-вверх), драйвером и коробом-усилителем; кузов/бамперы/рупор со скруглёнными рёбрами (фаска 2 сегмента, smooth shading) |
| Ford F-150 Police Responder (пикап) v8 | `lowpoly_police_pickup_v8.py` | `render_v8.png` | `export_police_pickup_game.py` → `police_pickup_v8.*` | чёрный пикап: белый капот, белая полоса на обеих дверях (одна надпись POLICE / RESPONDER), открытый кузов, TO PROTECT & SERVE / 911, кенгурятник с LED; на крыше багажник с крупным серым рупором-громкоговорителем на кронштейне (раструб вперёд-вверх), драйвером и коробом-усилителем; кузов/бамперы/рупор со скруглёнными рёбрами (фаска 2 сегмента, smooth shading) |
| Ford Crown Victoria Police Interceptor v9 | `lowpoly_crownvic_v9.py` | `render_v9.png` | `export_crownvic_game.py` → `crownvic_v9.*` | белый седан: золотые POLICE на крыле и задней четверти, золотой щит на двери, «116», чёрная решётка с синим овалом Ford, передний номер G14 011G, чёрные стальные диски с хромированными колпаками, мигалка синий–красный–белый–красный–синий; на крыше багажник с крупным серым рупором-громкоговорителем на кронштейне (раструб вперёд-вверх), драйвером и коробом-усилителем; кузов/бамперы/рупор со скруглёнными рёбрами (фаска 2 сегмента, smooth shading) |
| Ford Crown Victoria Sheriff v10 | `lowpoly_crownvic_sheriff_v10.py` | `render_v10.png` | `export_crownvic_sheriff_game.py` → `crownvic_sheriff_v10.*` | серебристый седан шерифа: песочная полоса вдоль борта, крупная надпись SHERIFF (золото с тёмной обводкой) на обе двери, золотая шестиконечная звезда шерифа на передней двери, мигалка красный–белый–красный, светлые серебристые диски, хромированная решётка с овалом Ford, янтарные полосы в бампере; на крыше багажник с крупным серым рупором-громкоговорителем на кронштейне (раструб вперёд-вверх), драйвером и коробом-усилителем; кузов/бамперы/рупор со скруглёнными рёбрами (фаска 2 сегмента, smooth shading) |
| Chevrolet Corvette C4 Police (купе) v11 | `lowpoly_corvette_police_v11.py` | `render_v11.png` | `export_corvette_game.py` → `corvette_v11.*` | белый низкий клиновидный Corvette C4: чёрная полоса на капоте и POLICE на капоте, крупная надпись POLICE на обеих дверях, чёрная полоса вдоль борта, прямоугольные фары с янтарными уголками, табличка CORVETTE спереди, 4 круглых красных фонаря сзади, светлые серебристые диски, мигалка синий–белый–красный |
| Smart Fortwo Police v12 | `lowpoly_smart_v12.py` | `render_v12.png` | `export_smart_v12.py` → `smart_v12.*` | чёрный микрокар (как остальные машины серии) с белым каркасом tridion, белые POLICE на двери и на капоте, белый щит полиции с синей печатью на двери, круглые фары в хроме, серебристая перекладина с туманками, номер NP SK 015 с синей полосой, мигалка синий–серый–красный, серебристые диски, антенна |
| Eurocopter AS350 Polícia Federal (вертолёт) v13 | `lowpoly_heli_v13.py` | `render_v13.png` | `export_heli_v13.py` → `heli_v13.*` | тёмно-синий вертолёт: белые POLICIA ★ FEDERAL на борту кабины под окнами, PF-303 на хвостовой балке, лобовое и боковые стёкла, 3-лопастный несущий винт с жёлтыми законцовками, киль с рулевым винтом и стабилизатором, полозья на А-образных стойках, выхлопные патрубки |
| Бронированный тюремный автобус (Prison Bus) v14 | `lowpoly_prison_bus_v14.py` | `render_v14.png` | `export_prison_bus_game.py` → `prison_bus_v14.*` | тёмный серо-зелёный бронеавтобус: ряд крупных зарешеченных окон, входная дверь за передней аркой (высокое окно с ламелями, диагональный раскос, ступенька), 6 багажных люков с замками внизу борта, PRISON BUS / DEPARTMENT OF CORRECTIONS / EMERGENCY EXIT, ряд мигалок синий–белый–красный ×2 по переднему краю крыши, белые габариты по кромкам, 2 прожектора, лобовое стекло с частыми ламелями, POLICE с круглым гербом и кластерами огней, бампер с 4 круглыми фарами за кенгурятником и угловыми фарами с янтарём |
| Crown Victoria «TAXI / POLICE» (пасхалка) v15 | `lowpoly_crownvic_taxi_v15.py` | `render_v15.png` | `export_crownvic_taxi_v15.py` → `crownvic_taxi_v15.*` | пасхалка-полиция Глендейла: чёрный перед с кенгурятником, номером 936, ценой «THIS RIDE IS ABOUT $15,549» и эмблемой-печатью на капоте; белая передняя дверь с «Glendale POLICE» и печатью города; жёлтая такси-корма с клетчатой полосой, «BEEN DRINKING?», «CHOOSE YOUR RIDE», «TAXI», «THIS RIDE IS ABOUT $6» и «CHECKER»; мигалка красный–белый–красный |
| Lamborghini Aventador Police (SCPD) v16 | `lowpoly_aventador_police_v16.py` | `render_v16.png` | `export_aventador_v16.py` → `aventador_v16.*` | чёрный низкий клиновидный Aventador: белые клинья на капоте с эмблемой-печатью (золото/зелень/звезда), белая дверь с чёрной надписью POLICE, белое «911» на переднем крыле, синие/белые диагонали на заднем крыле, белое POLICE с тёмной обводкой на носу, номер SLORN, Y-образные фары, воздухозаборники и сплиттер, антикрыло, диффузор, мигалка синий–синий–красный, антенна |
| Tesla Cybertruck LVMPD (полицейский гипертрак) v17 | `lowpoly_cybertruck_police_v17.py` | `render_v17.png` | `export_cybertruck_v17.py` → `cybertruck_v17.*` | угловатый клиновидный Cybertruck: белый нос/капот/двери, чёрные передние крылья с «Partners with the Community», белая дверь с печатью-звездой и «METROPOLITAN POLICE DEPARTMENT / POLICE», чёрный зад с «LVMPD», «POLICE» и красной LED-полосой, чёрные рамки стёкол, боковые стёкла подняты на уровень лобового (низ z≈1,19), надписи и печать подняты выше по двери, стеклянная крыша в чёрной окантовке, мигалка на кронштейнах с балкой и болтами, кабель к блоку на опорной плите, антенны на основаниях, фары — тёмный корпус, центральная LED-полоса, блоки фар и янтарные поворотники, чёрный бампер с LED-секциями и «METROPOLITAN POLICE», мигалка синий–белый–синий, антенны и блок на крыше, серые расширители арок, крупные внедорожные колёса |
| Renault Twizy POLIS (полицейский квадрицикл) v18 | `lowpoly_twizy_police_v18.py` | `render_v18.png` | `export_twizy_v18.py` → `twizy_v18.*` | бело-синий микрокар по референсу: узкий белый кузов с коротким носом, высокая кабина-арка, большое наклонное лобовое стекло в тёмной рамке по всему периметру, тёмная сине-серая крыша, боковые окна вшиты в оболочку кабины (одна деталь `Canopy`) с белой рамой-аркой, без силуэтов, синяя полоса POLIS с белыми полосками, чёрная панель с белой 12-конечной звездой и красным центром, синее POLIS спереди, ромб Renault в чёрной решётке, круглые фары в хроме, массивный чёрный бампер с янтарными поворотниками и воздухозаборником, колёса с серебристыми 5-спицевыми дисками на бирюзовой подложке, чёрные крылья-капюшоны над колёсами, одиночная синяя мигалка на крыше, зеркала, задние фонари, номер |
| Ford LTD Crown Victoria Police (классика 1980-х, длинный перед) v19 | `lowpoly_crownvic_classic_v19.py` | `render_v19.png` | `export_crownvic_classic_v19.py` → `crownvic_classic_v19.*` | классический трёхобъёмный седан с длинным плоским капотом и высоким прямым носом: чёрный кузов, белая крыша и белые стойки кабины, высокая прямоугольная хромированная решётка с вертикальными ламелями, квадратные фары (по две на сторону) в хроме, хромированные бамперы с клыками и янтарными уголками, шильдик-орнамент на капоте, золотой щит-герб на передней двери, белое POLICE на задней двери, «911» на заднем крыле, хром-молдинг по борту, антенна на багажнике, горизонтальные красные фонари, мигалка красный–белый–красный, чёрные стальные диски с хром-колпаками |
| Chicago Police Patrol (винтажный фургон 1920–30-х) v20 | `lowpoly_police_patrol_v20.py` | `render_v20.png` | `export_police_patrol_v20.py` → `police_patrol_v20.*` | винтажный патрульный фургон: узкий длинный чёрный капот с белыми надписями CHICAGO / POLICE на борту и хром-полосой по крышке, высокий хромированный радиатор с вертикальными ламелями, пробкой и фигуркой-орнаментом, круглые фары на стойках, двухполосный хромированный бампер с кронштейнами, высокая кабина с козырьком, лобовое и боковые стёкла с хром-рамками, дверные ручки, надпись CHICAGO POLICE DEPT. на двери, высокий задний кузов-будка с бортиком и крышей-козырьком, зарешёченные окна (2 на борт + одно сзади), золотая пятиконечная звезда с тёмным центром, красный фонарь за кабиной, крупное белое POLICE PATROL на борту, круглые задние фонари, хромированный задний бампер, шасси с осями, подножки с хром-полосой, изогнутые крылья над колёсами, 6-гранные колёса со спицами, ободом и хром-колпаками; крыша, кузов, капот, радиатор, бамперы и крылья со скруглёнными рёбрами (фаска 2 сегмента, smooth shading с острыми рёбрами по углу 42°) |
| Chevrolet Bel Air Patrol (полицейский круизер 1955–57) v21 | `lowpoly_chevy_police_v21.py` | `render_v21.png` | `export_chevy_v21.py` → `chevy_v21.*` | чёрно-белый винтажный седан 50-х: чёрный кузов с плавниками и хром-кромкой, белая крыша с хромированной рамкой стёкол, белая дверь с золотой звездой-печатью, золотое PATROL на переднем крыле, хромированная решётка с ламелями и надписью Chevrolet, круглые фары с козырьками, бампер с клыками и синим номером NEW YORK, красная мигалка-стакан на крыше, прожектор у стойки A, хром-«копьё» на задней четверти, круглые задние фонари, 6-гранные колёса с тёмным диском и хром-колпаком (как в серии) |
| Sheriff Monster Truck (Johnston County Sheriff, «мемный» монстр-трак) v23 | `lowpoly_sheriff_monster_v23.py` | `render_v23.png` | `export_sheriff_monster_v23.py` → `sheriff_monster_v23.*` | чёрный бронированный «короб» на гигантских 6-гранных колёсах с грунтозацепами (как в серии): золотые JOHNSTON COUNTY / SHERIFF на борту и корме, звезда-печать шерифа на борту и капоте, тёмные стёкла, капот с «горбом», жабрами и шпильками, решётчатая решётка с круглыми фарами, кенгурятник с прожекторами, туманки в бампере, тяжёлые бамперы с синими номерами, багажник на крыше с красно-синей балкой, арочные крылья-«брови» с накладками, болтами и брызговиками, рама с мостами и рессорами, 6-гранные тёмные диски |
| Ford Falcon XF Police — Victoria Police 1980-х v24 | `lowpoly_falcon_xf_police_v24.py` | `render_v24.png` | `export_falcon_xf_v24.py` → `falcon_xf_v24.*` | длинный бело-синий седан 1980-х в стиле Victoria Police: белый кузов, синяя полоса по борту, белое POLICE и синяя 5-конечная звезда на передней двери, синее VICTORIA POLICE на заднем крыле, хром-решётка с тёмной вставкой, 5 ламелями и синим овалом Ford, прямоугольные фары с хром-рамкой и разделителем, янтарные угловые фонари и повторители, тёмный бампер с хром-полосой и номером VIC 086, красно-янтарные задние фонари, синий овал на багажнике, 6-гранные колёса с серебристым диском, тёмным кольцом и хром-колпаком; на крыше багажник с рейлингами и ножками, крупный серый рупор-громкоговоритель на кронштейне (раструб вперёд-вверх) с драйвером, короб-усилитель, антенна и пара маячков (красный/синий); кузов, крыша, бамперы и рупор со скруглёнными рёбрами (фаска 2 сегмента, smooth shading с острыми рёбрами по углу 42°) |
| Hyundai Solaris Police с громкоговорителем v25 | `lowpoly_solaris_horn_v25.py` | `render_v25.png` | `export_solaris_horn_v25.py` → `solaris_horn_v25.*` | база v6 (чёрно-белый Solaris: чёрные капот/корма, белая кабина, POLICE / INTERCEPTOR на двери, 911 на корме, красно-бело-синяя мигалка на крыше), дополненная багажником на крыше (рейлинги, ножки, 3 поперечины) и крупным серым рупором-громкоговорителем на кронштейне (раструб вперёд-вверх, драйвер с колпаком в глубине), коробом-усилителем и антенной на багажнике; 6-гранные колёса серии (серебристый диск, тёмное кольцо, хром-колпак), кузов/крыша/бамперы/рупор со скруглёнными рёбрами (фаска 2 сегмента, smooth shading с острыми рёбрами по углу 42°) |
| Полицейский грузовик NYPD (Police Truck, мобильный командный пункт) v26 | `lowpoly_nypd_truck_v26.py` | `render_v26.png` | `export_nypd_truck_v26.py` → `nypd_truck_v26.*` | чёрный грузовик-короб на кабине cab-over: белая полоса по борту и диагональная полоса на кабине, крупные белые POLICE / NYPD / 911 EMERGENCY, щиты-печати NYPD на борту и двери, тёмные окна (два больших со скошенной кромкой + два узких в светлых рамках), белая нижняя юбка, тёмные арки колёс, световая балка и прожекторы на козырьке над кабиной, массивный серый бампер с туманками, 6-гранные колёса серии с серебристыми дисками и болтами |

## Сборка

Требуется Blender 5.3 (или 4.x/3.6):

```
blender -b --factory-startup -P lowpoly_crownvic_v9.py     # рендер render_v9.png
blender -b --factory-startup -P export_crownvic_game.py    # crownvic_v9.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_corvette_police_v11.py  # рендер render_v11.png
blender -b --factory-startup -P export_corvette_game.py         # corvette_v11.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_smart_v12.py            # рендер render_v12.png
blender -b --factory-startup -P export_smart_v12.py             # smart_v12.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_heli_v13.py             # рендер render_v13.png
blender -b --factory-startup -P export_heli_v13.py              # heli_v13.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_prison_bus_v14.py       # рендер render_v14.png
blender -b --factory-startup -P export_prison_bus_game.py       # prison_bus_v14.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_crownvic_taxi_v15.py    # рендер render_v15.png
blender -b --factory-startup -P export_crownvic_taxi_v15.py     # crownvic_taxi_v15.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_aventador_police_v16.py  # рендер render_v16.png
blender -b --factory-startup -P export_aventador_v16.py          # aventador_v16.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_cybertruck_police_v17.py  # рендер render_v17.png
blender -b --factory-startup -P export_cybertruck_v17.py          # cybertruck_v17.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_twizy_police_v18.py       # рендер render_v18.png
blender -b --factory-startup -P export_twizy_v18.py               # twizy_v18.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_crownvic_classic_v19.py  # рендер render_v19.png
blender -b --factory-startup -P export_crownvic_classic_v19.py   # crownvic_classic_v19.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_police_patrol_v20.py     # рендер render_v20.png
blender -b --factory-startup -P export_police_patrol_v20.py      # police_patrol_v20.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_chevy_police_v21.py     # рендер render_v21.png
blender -b --factory-startup -P export_chevy_v21.py            # chevy_v21.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_sheriff_monster_v23.py  # рендер render_v23.png
blender -b --factory-startup -P export_sheriff_monster_v23.py   # sheriff_monster_v23.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_falcon_xf_police_v24.py  # рендер render_v24.png
blender -b --factory-startup -P export_falcon_xf_v24.py          # falcon_xf_v24.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_solaris_horn_v25.py  # рендер render_v25.png
blender -b --factory-startup -P export_solaris_horn_v25.py          # solaris_horn_v25.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_nypd_truck_v26.py    # рендер render_v26.png
blender -b --factory-startup -P export_nypd_truck_v26.py     # nypd_truck_v26.blend / .glb / .fbx
```

Экспортные скрипты собирают иерархию для движка: корень (`PoliceCrownVic` / `PolicePickup` /
`PoliceSUV` / `Solaris` / `PoliceCorvette` / `PoliceSmart` / `PrisonBus` / `TaxiPoliceCrownVic` / `PoliceAventador` / `PoliceCybertruck` / `PoliceTwizy` / `PoliceCrownVicClassic` / `PolicePatrolVintage` / `PoliceChevyVintage` / `SheriffMonsterTruck` / `VictoriaPoliceFalconXF` / `VictoriaPoliceSolarisHorn` / `NypdPoliceTruck`) → `Chassis` (кузов и детали) + `Steer_FL/FR` → `Wheel_FL/FR`
(пивоты колёс в центре оси) + `Wheel_RL/RR`; анимация `WheelsSpin` (NLA-дорожка,
24 кадра, 24 fps, вращение вокруг X).

Вертолёт v13: корень `PoliceHeli` → `Chassis` + `RotorMain` (пivot на оси несущего винта,
вращение вокруг Z) + `RotorTail` (pivot втулки рулевого винта, вращение вокруг X);
NLA-дорожки `RotorSpin` / `TailRotorSpin`, 24 кадра, 24 fps.

## Стиль (кратко)

- Кузов и кабина — одна оболочка-лофт по 8-точечным поперечным сечениям с фасками.
- Стёкла — плоские накладки на гранях кузова (без объёма и отражений).
- Мигалка на крыше — один цельный меш: тёмный плинтус, цветные линзы со скосами
  и тёмные рёбра только на стыках разных цветов.
- Надписи ливреи — плоские меши из шрифта Blender, дублируются на обе стороны.
- В стиле нет швов дверей, ручек, молдингов, спиц; колёса — 6-гранные призмы.
