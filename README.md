# Low-poly машины (chamfered low-poly, Blender)

Единая коллекция low-poly моделей машин в стиле «chamfered low-poly»: плоские фаски,
реальный свет (Sun + холодный World, AgX Medium High Contrast, EEVEE), ортокамера
3/4 сверху (az=-45°, el=33°), кадр 1200×800, оливковый фон `#5C8249` с полосой `#628651`.

## Модели

| Модель | Скрипт | Рендер | Экспорт | Описание |
|---|---|---|---|---|
| Hyundai Solaris (полицейский седан) v6 | `lowpoly_solaris_v6.py` | `render_v6.png` | `export_solaris_game.py` → `solaris_v6.*` | белый седан: чёрные капот/корма, белая середина, POLICE / INTERCEPTOR / 911 |
| Ford Police Interceptor Utility (SUV) v7 | `lowpoly_police_suv_v7.py` | `render_v7.png` | `export_police_suv_game.py` → `police_suv_v7.*` | чёрный SUV: белая полоса, POLICE / INTERCEPTOR / 911, кенгурятник, LED в решётке |
| Ford F-150 Police Responder (пикап) v8 | `lowpoly_police_pickup_v8.py` | `render_v8.png` | `export_police_pickup_game.py` → `police_pickup_v8.*` | чёрный пикап: белый капот, белая полоса на обеих дверях (одна надпись POLICE / RESPONDER), открытый кузов, TO PROTECT & SERVE / 911, кенгурятник с LED |
| Ford Crown Victoria Police Interceptor v9 | `lowpoly_crownvic_v9.py` | `render_v9.png` | `export_crownvic_game.py` → `crownvic_v9.*` | белый седан: золотые POLICE на крыле и задней четверти, золотой щит на двери, «116», чёрная решётка с синим овалом Ford, передний номер G14 011G, чёрные стальные диски с хромированными колпаками, мигалка синий–красный–белый–красный–синий |
| Ford Crown Victoria Sheriff v10 | `lowpoly_crownvic_sheriff_v10.py` | `render_v10.png` | `export_crownvic_sheriff_game.py` → `crownvic_sheriff_v10.*` | серебристый седан шерифа: песочная полоса вдоль борта, крупная надпись SHERIFF (золото с тёмной обводкой) на обе двери, золотая шестиконечная звезда шерифа на передней двери, мигалка красный–белый–красный, светлые серебристые диски, хромированная решётка с овалом Ford, янтарные полосы в бампере |
| Chevrolet Corvette C4 Police (купе) v11 | `lowpoly_corvette_police_v11.py` | `render_v11.png` | `export_corvette_game.py` → `corvette_v11.*` | белый низкий клиновидный Corvette C4: чёрная полоса на капоте и POLICE на капоте, крупная надпись POLICE на обеих дверях, чёрная полоса вдоль борта, щит POLICE (золотой с тёмно-синим полем и звездой) на передних крыльях, дворники, утопленные ручки дверей, нижний воздухозаборник, выхлопные патрубки, прямоугольные фары с янтарными уголками, табличка CORVETTE спереди, 4 круглых красных фонаря сзади, светлые серебристые диски, мигалка синий–белый–красный |
| Smart Fortwo Police v12 | `lowpoly_smart_v12.py` | `render_v12.png` | `export_smart_v12.py` → `smart_v12.*` | чёрный микрокар с белым каркасом tridion, эмблема POLICE (золотой щит, тёмно-синее поле, золотой круг, тёмно-синяя звезда) на передней двери, белые POLICE на двери и на капоте, синяя полоса вдоль двери, круглые фары в тёмных стаканах, тёмная решётка, тёмный бампер с номером NP SK 015 с синей полосой, задние фонари и бампер с номером, компактная мигалка на крыше (синий/серый/красный), увеличенные 6-гранные колёса с серебристыми дисками |
| Eurocopter AS350 Polícia Federal (вертолёт) v13 | `lowpoly_heli_v13.py` | `render_v13.png` | `export_heli_v13.py` → `heli_v13.*` | тёмно-синий вертолёт: белые POLICIA ★ FEDERAL на борту кабины под окнами, PF-303 на хвостовой балке, вытянутый вперёд нос вместе с остеклением (лофт из 16 сечений с равномерной триангуляцией), панорамная остеклённая кабина как у AS350: вытянутое лобовое стекло (~37°), обращённое вперёд почти на всю высоту кабины, одним цельным полотном того же тёмного стекла, что и боковые (без стальной рамы и без центральной линии), с двумя горизонтальными дворниками внизу, заворот стёкол на боковины передка и большие дверные/задние окна, плавная линия крыши без горба от кабины к хвостовой балке, фара на носу в оправе, обтекатель мачты, воздухозаборник на капоте, трубка Пито и штыревая антенна на крыше, 3-лопастный несущий винт с жёлтыми законцовками, киль с рулевым винтом и стабилизатором, полозья на А-образных стойках, выхлопные патрубки |
| Бронированный тюремный автобус (Prison Bus) v14 | `lowpoly_prison_bus_v14.py` | `render_v14.png` | `export_prison_bus_game.py` → `prison_bus_v14.*` | тёмный серо-зелёный бронеавтобус: ряд крупных зарешеченных окон, входная дверь за передней аркой (высокое окно с ламелями, диагональный раскос, ступенька), 6 багажных люков с замками внизу борта, PRISON BUS / DEPARTMENT OF CORRECTIONS / EMERGENCY EXIT, ряд мигалок синий–белый–красный ×2 по переднему краю крыши, белые габариты по кромкам, 2 прожектора, лобовое стекло с частыми ламелями, POLICE с круглым гербом и кластерами огней, бампер с 4 круглыми фарами за кенгурятником и угловыми фарами с янтарём; корма: двустворчатая аварийная дверь в светлой раме с двумя зарешеченными окнами, петлями, тягами и запором, крупная надпись POLICE, блоки фонарей (красный/янтарный/белый/красный) в тёмных корпусах, янтарные габариты, номер, ступенька и красные отражатели на бампере, буксирная проушина, выхлопная труба и брызговики |
| Crown Victoria «TAXI / POLICE» (пасхалка) v15 | `lowpoly_crownvic_taxi_v15.py` | `render_v15.png` | `export_crownvic_taxi_v15.py` → `crownvic_taxi_v15.*` | пасхалка-полиция Глендейла: чёрный перед с кенгурятником, номером 936, ценой «THIS RIDE IS ABOUT $15,549» и эмблемой-печатью на капоте; белая передняя дверь с «Glendale POLICE» и печатью города; жёлтая такси-корма с клетчатой полосой, «BEEN DRINKING?», «CHOOSE YOUR RIDE», «TAXI», «THIS RIDE IS ABOUT $6» и «CHECKER»; мигалка красный–белый–красный |
| Lamborghini Aventador Police (SCPD) v16 | `lowpoly_aventador_police_v16.py` | `render_v16.png` | `export_aventador_v16.py` → `aventador_v16.*` | чёрный низкий клиновидный Aventador: белые клинья на капоте с эмблемой-щитом в стиле серии (золотая окантовка, тёмно-синее поле, золотой круг, тёмно-синяя звезда), белая дверь с чёрной надписью POLICE, белое «911» на переднем крыле, синие/белые диагонали на заднем крыле, белое POLICE с тёмной обводкой на носу, номер SLORN, Y-образные фары, воздухозаборники и сплиттер, антикрыло, диффузор, мигалка синий–синий–красный, антенна |
| Tesla Cybertruck LVMPD (полицейский гипертрак) v17 | `lowpoly_cybertruck_police_v17.py` | `render_v17.png` | `export_cybertruck_v17.py` → `cybertruck_v17.*` | угловатый клиновидный Cybertruck по фото: чёрный полицейский кузов с белыми боковыми дверями (POLICE, печать-звезда, METROPOLITAN POLICE DEPARTMENT), чёрные трапециевидные расширители арок, крупные колёса D=0.92 м, тонкие швы дверей, плоские стеклянные панели-лента (треугольник + трапеция) вплотную к рёбру крыши, «Partners with the Community» на переднем крыле, LVMPD на корме с печатью-звездой и «METROPOLITAN POLICE DEPARTMENT / POLICE», чёрный зад с «LVMPD», «POLICE» и красной LED-полосой, чёрные рамки стёкол, боковые стёкла подняты на уровень лобового (низ z≈1,19), надписи и печать подняты выше по двери, стеклянная крыша в чёрной окантовке, мигалка на кронштейнах с балкой и болтами, кабель к блоку на опорной плите, антенны на основаниях, фары — тёмный корпус, центральная LED-полоса, блоки фар и янтарные поворотники, чёрный бампер с LED-секциями и «METROPOLITAN POLICE», мигалка синий–белый–синий, антенны и блок на крыше, серые расширители арок, крупные внедорожные колёса |
| Renault Twizy POLIS (полицейский квадрицикл) v18 | `lowpoly_twizy_police_v18.py` | `render_v18.png` | `export_twizy_v18.py` → `twizy_v18.*` | бело-синий микрокар по референсу: узкий белый кузов с коротким носом, высокая кабина-арка, большое наклонное лобовое стекло в тёмной рамке по всему периметру, тёмная сине-серая крыша, боковые окна вшиты в оболочку кабины (одна деталь `Canopy`) с белой рамой-аркой, без силуэтов, синяя полоса POLIS с белыми полосками, чёрная панель с белой 12-конечной звездой и красным центром, синее POLIS спереди, ромб Renault в чёрной решётке, круглые фары в хроме, массивный чёрный бампер с янтарными поворотниками и воздухозаборником, колёса с серебристыми 5-спицевыми дисками на бирюзовой подложке, чёрные крылья-капюшоны над колёсами, одиночная синяя мигалка на крыше, зеркала, задние фонари, номер |
| Ford LTD Crown Victoria Police (классика 1980-х, длинный перед) v19 | `lowpoly_crownvic_classic_v19.py` | `render_v19.png` | `export_crownvic_classic_v19.py` → `crownvic_classic_v19.*` | классический трёхобъёмный седан с длинным плоским капотом и высоким прямым носом: чёрный кузов, белая крыша и белые стойки кабины, высокая прямоугольная хромированная решётка с вертикальными ламелями, квадратные фары (по две на сторону) в хроме, хромированные бамперы с клыками и янтарными уголками, шильдик-орнамент на капоте, золотой щит-герб на передней двери, белое POLICE на задней двери, «911» на заднем крыле, хром-молдинг по борту, антенна на багажнике, горизонтальные красные фонари, мигалка красный–белый–красный, чёрные стальные диски с хром-колпаками |
| Chicago Police Patrol (винтажный фургон 1920–30-х) v20 | `lowpoly_police_patrol_v20.py` | `render_v20.png` | `export_police_patrol_v20.py` → `police_patrol_v20.*` | винтажный патрульный фургон: узкий длинный чёрный капот с белыми надписями CHICAGO / POLICE на борту и хром-полосой по крышке, высокий хромированный радиатор с вертикальными ламелями, пробкой и фигуркой-орнаментом, круглые фары на стойках, двухполосный хромированный бампер с кронштейнами, высокая кабина с цельной скруглённой крышей-плитой в стиле будки, передняя кромка которой выступает козырьком над лобовым стеклом, лобовое и боковые стёкла с хром-рамками, дверные ручки, надпись CHICAGO POLICE DEPT. на двери, высокий задний кузов-будка с бортиком и крышей-козырьком, зарешёченные окна (2 на борт + одно сзади), золотая пятиконечная звезда с тёмным центром, красный фонарь за кабиной, крупное белое POLICE PATROL на борту, круглые задние фонари, хромированный задний бампер, шасси с осями, подножки с хром-полосой, изогнутые крылья над колёсами, 6-гранные колёса со спицами, ободом и хром-колпаками; крыша, кузов, капот, радиатор, бамперы и крылья со скруглёнными рёбрами (фаска 2 сегмента, smooth shading с острыми рёбрами по углу 42°) |
| Chevrolet Bel Air Patrol (полицейский круизер 1955–57) v21 | `lowpoly_chevy_police_v21.py` | `render_v21.png` | `export_chevy_v21.py` → `chevy_v21.*` | чёрно-белый винтажный седан 50-х: чёрный кузов с плавниками и хром-кромкой, белая крыша с хромированной рамкой стёкол, белая дверь с золотой звездой-печатью, золотое PATROL на переднем крыле, хромированная решётка с ламелями и надписью Chevrolet, круглые фары с козырьками, бампер с клыками и синим номером NEW YORK, красная мигалка-стакан на крыше, прожектор у стойки A, хром-«копьё» на задней четверти, круглые задние фонари, 6-гранные колёса с тёмным диском и хром-колпаком (как в серии) |
| Sheriff Monster Truck (Johnston County Sheriff, «мемный» монстр-трак) v23 | `lowpoly_sheriff_monster_v23.py` | `render_v23.png` | `export_sheriff_monster_v23.py` → `sheriff_monster_v23.*` | чёрный бронированный «короб» на гигантских 6-гранных колёсах с грунтозацепами (как в серии): золотые JOHNSTON COUNTY / SHERIFF на борту и корме, звезда-печать шерифа на борту и капоте, тёмные стёкла, капот с «горбом», жабрами и шпильками, решётчатая решётка с круглыми фарами, кенгурятник с прожекторами, туманки в бампере, тяжёлые бамперы с синими номерами, багажник на крыше с красно-синей балкой, арочные крылья-«брови» с накладками, болтами и брызговиками, рама с мостами и рессорами, 6-гранные тёмные диски |
| Ford Falcon XF Police — Victoria Police 1980-х v24 | `lowpoly_falcon_xf_police_v24.py` | `render_v24.png` | `export_falcon_xf_v24.py` → `falcon_xf_v24.*` | длинный бело-синий седан 1980-х в стиле Victoria Police: белый кузов, синяя полоса по борту, белое POLICE и синяя 5-конечная звезда на передней двери, синее VICTORIA POLICE на заднем крыле, хром-решётка с тёмной вставкой, 5 ламелями и синим овалом Ford, прямоугольные фары с хром-рамкой и разделителем, янтарные угловые фонари и повторители, тёмный бампер с хром-полосой и номером VIC 086, красно-янтарные задние фонари, синий овал на багажнике, 6-гранные колёса с серебристым диском, тёмным кольцом и хром-колпаком; на крыше багажник с рейлингами и ножками, крупный серый рупор-громкоговоритель на кронштейне (раструб вперёд-вверх) с драйвером, короб-усилитель, антенна и пара маячков (красный/синий); кузов, крыша, бамперы и рупор со скруглёнными рёбрами (фаска 2 сегмента, smooth shading с острыми рёбрами по углу 42°) |
| Hyundai Solaris Police с громкоговорителем v25 | `lowpoly_solaris_horn_v25.py` | `render_v25.png` | `export_solaris_horn_v25.py` → `solaris_horn_v25.*` | база v6 (чёрно-белый Solaris: чёрные капот/корма, белая кабина, POLICE / INTERCEPTOR на двери, 911 на корме, красно-бело-синяя мигалка на крыше), дополненная багажником на крыше (рейлинги, ножки, 3 поперечины) и крупным серым рупором-громкоговорителем на кронштейне (раструб вперёд-вверх, драйвер с колпаком в глубине), коробом-усилителем и антенной на багажнике; 6-гранные колёса серии (серебристый диск, тёмное кольцо, хром-колпак), кузов/крыша/бамперы/рупор со скруглёнными рёбрами (фаска 2 сегмента, smooth shading с острыми рёбрами по углу 42°) |
| Полицейский грузовик POLICE (Police Truck, мобильный командный пункт) v26 | `lowpoly_nypd_truck_v26.py` | `render_v26.png` | `export_nypd_truck_v26.py` → `nypd_truck_v26.*` | чёрный грузовик-короб на кабине cab-over: белая полоса по борту и диагональная полоса на кабине, крупные белые POLICE / 911 EMERGENCY, эмблемы POLICE (белый овал с синим полем и звездой) на борту и двери, тёмные окна (два больших со скошенной кромкой + два узких в светлых рамках), белая нижняя юбка, тёмные арки колёс, наклонный передок с двухсекционным лобовым стеклом, круглыми фарами и эмблемой POLICE, массивный серый бампер с решёткой и туманками, объёмные брызговики-арки над передними колёсами, световая балка и прожекторы на козырьке над кабиной, 6-гранные колёса серии с серебристыми дисками и болтами |
| Винтажный полицейский седан 1930-х–40-х («78 P.C.T.») v27 | `lowpoly_vintage_police_v27.py` | `render_v27.png` | `export_vintage_police_v27.py` → `vintage_police_v27.*` | базовая версия, чёрно-белый обтекаемый седан: чёрный кузов и крылья, белая крыша и верх кабины, высокая узкая хромированная решётка с ламелями, круглые фары в обтекателях на крыльях, хром-бампер с клыками вплотную к решётке на кованых кронштейнах к раме (спереди и сзади), номер POLICE / 78 PCT, «78» и «PCT.» на передней двери, POLICE на задней, дворники на лобовом стекле, узкая хром-полоса по центру капота, вертикальные швы дверей, два красных маячка на передке крыши, хромированные водостоки по краям крыши, антенна и крупная тёмно-синяя цифра «78» на крыше (читается с воздуха, плоская декаль), большие хром-колпаки; кузов/бамперы со скруглёнными рёбрами (фаска 2 сегмента, smooth shading) |
| Полицейский фургон POLICE (Police Van, высокий фургон-панель) v29 | `lowpoly_nypd_van_v29.py` | `render_v29.png` | `export_nypd_van_v29.py` → `nypd_van_v29.*` | чёрный высокий фургон: две надписи на борту — крупные белые PATROL на задней боковине и POLICE курсивом на передней двери, эмблемы POLICE (золотой щит с тёмно-синим полем, золотым кругом и тёмно-синей звездой) на крыле, двери, корме, капоте и скате крыши, удлинённый капот и протяжённое наклонное лобовое стекло, тёмные окна кабины, решётка с хром-ламелями и эмблемой, фары с янтарными уголками, тёмный бампер с номером POLICE, световая балка (красный/белый) на переднем свесе крыши, два серебристых обтекателя, белый кондиционер на крыше, увеличенные 6-гранные колёса серии с тёмными дисками |
| Винтажный полицейский седан с громкоговорителем v30 (кастом) | `lowpoly_vintage_police_horn_v30.py` | `render_v30.png` | `export_vintage_police_horn_v30.py` → `vintage_police_horn_v30.*` | кастомная копия v27, синхронизированная с её доработками (передний бампер вплотную к решётке на кованых кронштейнах, задние кронштейны, номер POLICE / 78 PCT, дворники, хром-полоса по центру капота, швы дверей, водостоки по краям крыши); на крыше багажник с крупным серым рупором-громкоговорителем на кронштейне (раструб вперёд-вверх), драйвером, коробом-усилителем, антенна на багажнике; кузов/бамперы/рупор со скруглёнными рёбрами |
| Ford Police Interceptor Utility (SUV) с громкоговорителем v31 (кастом к v7) | `lowpoly_police_suv_horn_v31.py` | `render_v31.png` | `export_police_suv_horn_v31.py` → `police_suv_horn_v31.*` | кастомная копия v7: база + на крыше длинный багажник с крупным серым рупором-громкоговорителем на кронштейне (раструб вперёд-вверх), драйвером, коробом-усилителем и антенной; кузов/бамперы/рупор со скруглёнными рёбрами (фаска 2 сегмента, smooth shading), колёса Tire/Rim/RimRing/Cap |
| Ford F-150 Police Responder (пикап) с громкоговорителем v32 (кастом к v8) | `lowpoly_police_pickup_horn_v32.py` | `render_v32.png` | `export_police_pickup_horn_v32.py` → `police_pickup_horn_v32.*` | кастомная копия v8: база + на крыше багажник с крупным серым рупором-громкоговорителем, драйвером, кронштейном, коробом-усилителем и антенной; мигалка сдвинута вперёд; кузов/бамперы/рупор со скруглёнными рёбрами |
| Ford Crown Victoria Police Interceptor с громкоговорителем v33 (кастом к v9) | `lowpoly_crownvic_horn_v33.py` | `render_v33.png` | `export_crownvic_horn_v33.py` → `crownvic_horn_v33.*` | кастомная копия v9: база + на крыше багажник с крупным серым рупором-громкоговорителем, драйвером, кронштейном, коробом-усилителем и антенной; кузов/бамперы/рупор со скруглёнными рёбрами, колёса Tire/Rim/RimRing/Cap |
| Ford Crown Victoria Sheriff с громкоговорителем v34 (кастом к v10) | `lowpoly_crownvic_sheriff_horn_v34.py` | `render_v34.png` | `export_crownvic_sheriff_horn_v34.py` → `crownvic_sheriff_horn_v34.*` | кастомная копия v10: база + на крыше багажник с крупным серым рупором-громкоговорителем, драйвером, кронштейном, коробом-усилителем и антенной; кузов/бамперы/рупор со скруглёнными рёбрами |
| Бронированный полицейский грузовик SWAT (Police SWAT Truck) v28 | `lowpoly_swat_truck_v28.py` | `render_v28.png` | `export_swat_truck_v28.py` → `swat_truck_v28.*` | тёмно-синий (графит) бронированный фургон на капотной кабине: капот с решёткой и прутьями-отбойником, тяжёлый бампер с жёлто-чёрными полосами, лобовое стекло в защитной решётке, козырёк с красно-бело-синей световой балкой, короб с дверью, зарешёченными окнами и жалюзи, белые SWAT / POLICE на бортах, POLICE на двери кабины, SWAT на капоте и корме, жёлто-чёрные полосы у нижних углов короба, габаритные огни, зеркала, ступени, 6-гранные колёса серии |
| Бронированный полицейский грузовик SWAT v3 (версия 3) v36 | `lowpoly_swat_truck_v36.py` | `render_v36.png` | `export_swat_truck_v36.py` → `swat_truck_v36.*` | полностью по референсу, узел «кабина — короб»: крыша кабины поднята и влита в козырёк короба (единая крыша без зазора), козырёк во всю ширину нависает над стеклом с балкой на переднем крае и тремя янтарными габаритами; лобовое стекло в рамной решётке-клетке; угловые бронестойки на стыке кабины и короба; расширенные арки передних колёс; табличка-знак на двери кабины; выше окно кабины; остальное как в v28 |
| Полицейский мотоцикл NYPD (Police Motorcycle, touring) v37 | `lowpoly_police_motorcycle_v37.py` | `render_v37.png` | `export_police_motorcycle_v37.py` → `police_motorcycle_v37.*` | белый touring-мотоцикл в стиле NYPD: белый обтекатель-«батвинг» с тёмной надписью POLICE и тёмным ветровиком, хромавая фара с синим (справа) и красным (слева) проблесковыми огнями и янтарными поворотниками, белый бак с золотым щитом-печатью NYPD, белое переднее крыло, чёрные жёсткие кофры с белой надписью POLICE и хромовыми дугами, чёрный задний кофр на багажнике с синим/красным фонарями, чёрное седло, хромовый V-twin (цилиндры с рёбрами, круглые крышки воздухоочистителя и первичной передачи), двойной хромовый выхлоп, хромовые вилки и руль с зеркалами, 6-гранные колёса серии |
| Полицейский эвакуатор POLICE (Ford F-series Tow Truck) v38 | `lowpoly_nypd_tow_truck_v38.py` | `render_v38.png` | `export_nypd_tow_truck_v38.py` → `nypd_tow_truck_v38.*` | чёрный капотный эвакуатор в стиле POLICE: белая полоса и белые POLICE на двери, борту, корме и номерах, эмблема-щит POLICE (золото/тёмно-синий/звезда) на двери и решётке, чёрный тяжёлый бампер с трубчатым отбойником-кенгурятником, решётка с хром-планками, чёрные расширенные арки колёс, янтарная световая балка и пять янтарных габаритов на крыше, зеркала на двух кронштейнах, подножки, кузов-платформа с ящиками, белая стрела-кран с гидроцилиндром, лебёдкой, шкивом, тросом и поперечиной с цепями, два запасных колеса за кабиной, 6-гранные колёса серии |
| Полицейский катер NYPD (Harbor Patrol, POLICE / MARINE 1) v39 | `lowpoly_police_boat_v39.py` | `render_v39.png` | `export_police_boat_v39.py` → `police_boat_v39.*` | тёмно-синий катер: серебристо-белая полоса по борту с чёрной надписью POLICE, белая MARINE 1 на тёмно-синей кормовой части борта, серебристая каюта с тёмными окнами и щитом-эмблемой NYPD на борту, белая крыша с козырьком, носовые и кормовые леера, белый радиолокатор и световая балка (красный/белый/синий) на крыше, прожектор, антенны, два подвесных мотора на транце, люки на палубе, кнехты, ходовые огни |
| Dodge Charger Police (полицейский седан с белыми дверями) v40 | `lowpoly_charger_v40.py` | `render_v40.png` | `export_charger_v40.py` → `charger_v40.*` | чёрный низкий седан 5.04 × 1.90 × 1.47 м по референсу: белая панель обеих боковых дверей с чёрными POLICE (курсив) и PROTECT & SERVE, белое 911 на задней четверти и на переднем бампере, матовое тёмно-серое POLICE на капоте, узкая чёрная решётка с ламелями, тёмные фары с белой LED-полосой, нижний воздухозаборник, кенгурятник с высокими стойками и «крыльями», два круглых прожектора на стойках A, низкопрофильная балка на крыше (синий–белый–красный–белый–синий), спойлер на багажнике, красно-чёрная полоса фонарей и номер 911 на корме, 6-гранные колёса серии с тёмными стальными дисками и хром-колпачком |
| Полицейский пикап в стиле Cybertruck (обычный кузов) v41 | `lowpoly_cybertruck_police_v41.py` | `render_v41.png` | `export_cybertruck_v41.py` → `cybertruck_v41.*` | вариант 1 к v17: угловатое тёмное стекло как у Cybertruck, но на нормальном кузове пикапа — капот, наклонное лобовое (~48°), ровная крыша, кабина с дверными окнами обычной формы и грузовой борт; белый нос/капот/двери, чёрные передние крылья с «Partners with the Community», печать-звезда и «METROPOLITAN POLICE DEPARTMENT / POLICE» на двери, чёрный зад с «LVMPD», LED-полоса спереди и красная сзади, мигалка синий–белый–синий, антенны и блок на крыше, серые расширители арок, крупные внедорожные колёса |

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
blender -b --factory-startup -P lowpoly_vintage_police_v27.py  # рендер render_v27.png
blender -b --factory-startup -P export_vintage_police_v27.py       # vintage_police_v27.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_vintage_police_horn_v30.py  # рендер render_v30.png
blender -b --factory-startup -P export_vintage_police_horn_v30.py       # vintage_police_horn_v30.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_police_suv_horn_v31.py     # рендер render_v31.png
blender -b --factory-startup -P export_police_suv_horn_v31.py     # police_suv_horn_v31.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_police_pickup_horn_v32.py  # рендер render_v32.png
blender -b --factory-startup -P export_police_pickup_horn_v32.py  # police_pickup_horn_v32.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_crownvic_horn_v33.py       # рендер render_v33.png
blender -b --factory-startup -P export_crownvic_horn_v33.py       # crownvic_horn_v33.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_crownvic_sheriff_horn_v34.py # рендер render_v34.png
blender -b --factory-startup -P export_crownvic_sheriff_horn_v34.py # crownvic_sheriff_horn_v34.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_nypd_van_v29.py     # рендер render_v29.png
blender -b --factory-startup -P export_nypd_van_v29.py      # nypd_van_v29.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_swat_truck_v28.py    # рендер render_v28.png
blender -b --factory-startup -P export_swat_truck_v28.py     # swat_truck_v28.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_swat_truck_v36.py    # рендер render_v36.png
blender -b --factory-startup -P export_swat_truck_v36.py     # swat_truck_v36.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_police_motorcycle_v37.py  # рендер render_v37.png
blender -b --factory-startup -P export_police_motorcycle_v37.py   # police_motorcycle_v37.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_nypd_tow_truck_v38.py  # рендер render_v38.png
blender -b --factory-startup -P export_nypd_tow_truck_v38.py   # nypd_tow_truck_v38.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_police_boat_v39.py      # рендер render_v39.png
blender -b --factory-startup -P export_police_boat_v39.py       # police_boat_v39.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_charger_v40.py         # рендер render_v40.png
blender -b --factory-startup -P export_charger_v40.py          # charger_v40.blend / .glb / .fbx
blender -b --factory-startup -P lowpoly_cybertruck_police_v41.py  # рендер render_v41.png
blender -b --factory-startup -P export_cybertruck_v41.py          # cybertruck_v41.blend / .glb / .fbx
```

Экспортные скрипты собирают иерархию для движка: корень (`PoliceCrownVic` / `PolicePickup` /
`PoliceSUV` / `PoliceSUVHorn` / `Solaris` / `PoliceCorvette` / `PoliceSmart` / `PrisonBus` / `TaxiPoliceCrownVic` / `PoliceAventador` / `PoliceCybertruck` / `PoliceTwizy` / `PoliceCrownVicClassic` / `PolicePatrolVintage` / `PoliceChevyVintage` / `SheriffMonsterTruck` / `VictoriaPoliceFalconXF` / `VictoriaPoliceSolarisHorn` / `NypdPoliceTruck` / `VintagePoliceSedan` / `VintagePoliceSedanHorn` / `PolicePickupHorn` / `PoliceCrownVicHorn` / `SheriffCrownVicHorn` / `PoliceMotorcycle` / `NypdBoat` / `PoliceCharger`) → `Chassis` (кузов и детали) + `Steer_FL/FR` → `Wheel_FL/FR`
(пивоты колёс в центре оси) + `Wheel_RL/RR`; анимация `WheelsSpin` (NLA-дорожка,
24 кадра, 24 fps, вращение вокруг X).

Вертолёт v13: корень `PoliceHeli` → `Chassis` + `RotorMain` (пivot на оси несущего винта,
вращение вокруг Z) + `RotorTail` (pivot втулки рулевого винта, вращение вокруг X);
NLA-дорожки `RotorSpin` / `TailRotorSpin`, 24 кадра, 24 fps.

Катер v39: корень `NypdBoat` → `Hull` (корпус, каюта, крыша, леера, моторы, палуба и надписи ливреи; без анимации).

## Стили (кратко)

Полицейские машины делятся на три стиля (подробнее — [STYLE_GUIDE.md](STYLE_GUIDE.md), на сайте — блок «Стили полицейских машин»):

- **POLICE** — обычная полиция: значок-щит (золотая окантовка, тёмно-синее поле, золотой круг с тёмно-синей пятиконечной звездой), синие полосы и надписи `POLICE`. Стиля NYPD нет — все NYPD-машины переводятся в POLICE.
- **SHERIFF** — шериф: золотая шестиконечная звезда шерифа, золотые/песочные полосы и надписи `SHERIFF`.
- **Old POLICE** — старая полиция (машины 1980-х и старше): старинный значок Old POLICE и ретро-ливрея.

## Стиль (кратко)

- Кузов и кабина — одна оболочка-лофт по 8-точечным поперечным сечениям с фасками.
- Стёкла — плоские накладки на гранях кузова (без объёма и отражений).
- Мигалка на крыше — один цельный меш: тёмный плинтус, цветные линзы со скосами
  и тёмные рёбра только на стыках разных цветов.
- Надписи ливреи — плоские меши из шрифта Blender, дублируются на обе стороны.
- В стиле нет швов дверей, ручек, молдингов, спиц; колёса — 6-гранные призмы.


## Тайлы поверхности (map tiles, Godot 4)

Покрытие — просто однотонный цвет, без трещин/пятен/швов/сколов. Тайлы 1×1 (кроме compound 3×3):
flat shading, без текстур и UV, <=150 трис, верх Z=0, плита вниз до -0.10, рельеф/бордюр вверх до +0.03.

### Бетон с бордюром
Плита `#9AA0A6`, бордюр `#6F757B` (темнее плиты, со скруглёнными углами). В доке плагина карточка так и называется — «Бетон с бордюром».
Скруглены выпуклые углы бордюра (внешний радиус `0.16`, внутренний `0.06`, по 2 сегмента на четверть дуги), а плита-основание отсечена по скруглённому контуру бордюра — за бордюр ничего не торчит. Внутренние углы, где бордюр огибает угол плиты, тоже скруглены.

| Тайл | Файл GLB | Трис | Описание |
|---|---|---|---|
| compound 3x3 | tile_concrete__compound__3x3.glb | 116 | единый меш 3×3: плита + сплошной бордюр со скруглёнными углами, без швов |
| fill | tile_concrete__full__v01.glb | 12 | однотонный серый бетон, без бордюра |
| curb n/e/s/w | tile_concrete__curb__{n,e,s,w}.glb | 22 | бордюр вдоль стороны (+Y/+X/-Y/-X) |
| curb nw/ne/se/sw | tile_concrete__curb__{nw,ne,se,sw}.glb | 48 | угловой бордюр (низкий профиль +0.03), скруглённый выпуклый угол |
| curb ns/ew | tile_concrete__curb__{ns,ew}.glb | 32 | бордюр на двух противоположных сторонах |
| curb nse/new/nsw/esw | tile_concrete__curb__{nse,new,nsw,esw}.glb | 74 | бордюр на трёх сторонах, два скруглённых угла |
| curb nsew | tile_concrete__curb__nsew.glb | 116 | бордюр на всех четырёх сторонах, кольцо со скруглёнными углами |
| inner_corner | tile_concrete__curb__inner_corner.glb | 16 | внутренний уголок бордюра 0.10×0.10 со скруглённым внутренним углом (r = 0.06) |
| corner_fill | tile_ground__corner_fill.glb | 12 | уголок-заплатка в скруглённый внешний угол бетона (12 трис, верх Z=0, низ −0.10), красится в цвет диагонального грунта: почва #7A6144, трава #5C933F, тропинка #A98F68, песок #D8C286 |

### Трава
Однотонная зелёная плита `#5C933F` (естественный цвет газона, чуть ярче), без деталей, травинок и бордюра (покрытие = просто цвет).

| Тайл | Файл GLB | Трис | Описание |
|---|---|---|---|
| compound 3x3 | tile_grass__compound__3x3.glb | 12 | единый меш 3×3: ровная зелёная плита |
| full | tile_grass__full__v01.glb | 12 | тайл 1×1: ровная зелёная плита |

### Цветные бетоны (подтипы)
Плиты 1×1 с объёмным бордюром (116 трис каждая, как у серого бетона: скруглённые углы, плита отсечена по контуру бордюра); в плагине бордюр включается автоматически по соседям:

| Тайл | Файл GLB | Плита | Бордюр |
|---|---|---|---|
| розовый бетон | tile_concrete_pink__full__v01.glb | `#D9A3A3` | `#E6E6E1` |
| белый бетон | tile_concrete_white__full__v01.glb | `#E6E6E1` | `#BFBFBA` |
| чёрный бетон | tile_concrete_black__full__v01.glb | `#3C3D40` | `#E6E6E1` |
| жёлтый бетон | tile_concrete_yellow__full__v01.glb | `#C4B263` | `#8A7538` |
| синий бетон | tile_concrete_blue__full__v01.glb | `#6F9CC6` | `#3F5E80` |
| фиолетовый бетон | tile_concrete_purple__full__v01.glb | `#B79CC7` | `#7C3A63` |

### Тропинка, вытоптанная земля и песок
Простые однотонные плиты 1×1 (такой же куб, как трава и бетон), только разного цвета:

| Тайл | Файл GLB | Трис | Цвет | Описание |
|---|---|---|---|---|
| тропинка | tile_path__full__v01.glb | 12 | `#A98F68` | светлый грунт |
| вытоптанная земля | tile_earth__full__v01.glb | 12 | `#7A6144` | утоптанный коричневый грунт |
| песок | tile_sand__full__v01.glb | 12 | `#D8C286` | песочно-жёлтый песок |

- На сайте показываются два собранных тайла 3×3 (бетон с бордюром и трава), три плиты 1×1 (тропинка, земля, песок) и шесть цветных бетонов 1×1 с бордюром. В доке плагина карточки разделены на категории «Бетон» и «Трава и грунт». У всех бетонов с бордюром низкий бордюр (+0.03), у внутренних уголков скруглённый угол под тайл почвы. Выемка в скруглённом внешнем углу бетона автоматически заполняется уголком-заплаткой в цвет диагонального грунтового тайла — если по диагонали лежит почва/земля, дырка заделывается почвой (#7A6144).
- Дополнительно в репозитории лежат отдельные тайлы и листы превью:
  `concrete_preview_top.png`, `concrete_preview_angle.png`, `concrete_assembly_angle.png`.
- Генератор: `gen_map_tiles.py` (Blender 5.3: `blender -b --factory-startup -P gen_map_tiles.py`),
  палитра — `palette.json`, метаданные — `tiles.json`.
- Сайт-галерея с 3D-просмотром: https://altf4-gif.github.io/lowpoly-cars/ (раздел «Тайлы поверхности»).

### Godot-плагин расстановки тайлов

В папке [`godot_map_tiles_placer/`](godot_map_tiles_placer/) — готовый проект Godot 4 с плагином
`addons/map_tiles_placer`: расстановка тайлов «Бетон с бордюром», «Трава», «Тропинка», «Земля», «Песок» и цветные бетоны (розовый, белый, чёрный, жёлтый, синий, фиолетовый) по сетке 1 м кликами мыши,
ghost-предпросмотр, поворот, Undo/Redo и авто-бордюр бетона по соседям (16 масок + внутренние
уголки). Подробности и инструкция — в `godot_map_tiles_placer/README.md`.
