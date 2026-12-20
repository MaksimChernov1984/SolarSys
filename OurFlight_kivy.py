import math
from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import Label as CoreLabel
from kivy.uix.checkbox import CheckBox
from kivy.uix.label import Label
from kivy.uix.tabbedpanel import TabbedPanel
from kivy.uix.widget import Widget
from kivy.graphics import (Color, Ellipse, Line, Rectangle)



class Container(TabbedPanel): 
    # строим траекторию
    def pathed(self):
        try:
            global rad01, rad02, alf , bet1, t00, t02, bet2, l1, acos0
           
            rad01 = float(self.rad01.text)
            rad02 = float(self.rad02.text)
            alf = float(self.alf.text)*3.14159/180  
            bet1 = float(self.bet1.text)*3.14159/180
            t00 = float(self.t00.text) if self.spn_p00.text == 'сут' else int(self.t00.text)*365
            t02 = float(self.t02.text) if self.spn_p02.text == 'сут' else int(self.t02.text)*365 

            # значения для разработки
            # rad01 = 150
            # rad02 = 228
            # alf = 30*0.1745 
            # bet1 = 45*0.1745
            # t00 = 689
            # t02 = 489

            bet2 = bet1+t02*6.28/t00  
            l1 = ((rad02*math.cos(bet2)-rad01*math.cos(alf))**2+
                      ((rad02*math.sin(bet2)-rad01*math.sin(alf))**2))**0.5  # длина пути ракеты по теореме Пифагора
            self.lbl_l1.text = 'Длина пути ракеты '+str(round(l1))+' млн.км'
            self.lbl_v1.text = 'Скорость ракеты '+str(('{0:,}'.format(round(l1*1_000_000/(t02*3600*24), 1))).replace(',', ' '))+' км/сек'
            acos0 = math.acos((rad02*math.cos(bet2)-rad01*math.cos(alf))/l1)  # угол направления ракеты в радианах
            if bet2 >= 6.28319:  # если объект прошёл больше одного круга
                bet2 = bet2%6.28319
            if 0 < bet2 < alf or (3.14159-alf) < bet2 < 6.28319:  # если ракета севернее конечного положения объекта
                acos0 = -acos0 
            self.lbl_bet2.text = 'Курс ракеты '+str(round((acos0)*57.2958))+' град.'  # курс ракеты
        except:
            self.lbl_l1.text = 'Проверьте ввод.'
            self.lbl_v1.text = 'Проверьте ввод.'
            self.lbl_bet2.text = 'Проверьте ввод.'
        
    # чертим траекторию
    def draw_path(self, for_animation=False):
        self.stop_rocket_animation()
        self.stop_animation()
        with self.canvas.after:
            try:
                self.canvas.after.clear()
                self.sunX = 350  # центр координат по X
                self.sunY = 850  # центр координат по Y
                self.maxrad = 250  # радиус бОльшей орбиты
                sunX = self.sunX
                sunY = self.sunY
                maxrad = self.maxrad
                # sunY = 320  # временный центр координат по Y для разработки
                # maxrad = 120  # временный радиус бОльшей орбиты для разработки
                Ra = maxrad/max(rad01, rad02)  # коэффициент под размер экрана
                self.Ra = Ra                
                minrad = Ra*(min(rad01, rad02))  # радиус меньшей орбиты
                if rad01 < rad02:
                    self.orbit2 = Ellipse(pos=(sunX-maxrad, sunY-maxrad), size=(maxrad*2, maxrad*2), color=Color(1, 0, 0))  # орбита 2
                else:
                    self.orbit2 = Ellipse(pos=(sunX-maxrad, sunY-maxrad), size=(maxrad*2, maxrad*2), color=Color(0, 0, 1))  # орбита 2
                self.orbit2a = Ellipse(pos=(sunX-maxrad+1, sunY-maxrad+1), size=(maxrad*2-2, maxrad*2-2), color=Color(0, 0.05, 0.1))  # линия орбиты 2
                if rad01 < rad02:
                    self.orbit1 = Ellipse(pos=(sunX-minrad, sunY-minrad), size=(minrad*2, minrad*2), color=Color(0, 0, 1))  # орбита 1
                else:
                    self.orbit1 = Ellipse(pos=(sunX-minrad, sunY-minrad), size=(minrad*2, minrad*2), color=Color(1, 0, 0))  # орбита 1
                self.orbit1a = Ellipse(pos=(sunX-minrad+1, sunY-minrad+1), size=(minrad*2-2, minrad*2-2), color=Color(0, 0.05, 0.1))  # линия орбиты 1
                self.axX = Line(points=(sunX, sunY+maxrad+20, sunX, sunY-maxrad-20), 
                                color=Color(1,1,1), width=1)  # ось X
                self.axX = Line(points=(sunX+maxrad+20, sunY, sunX-maxrad-20, sunY), 
                                color=Color(1,1,1), width=1)  # ось Y
                self.orbit_center = Ellipse(pos=(sunX-10, sunY-10), size=(20, 20), color=Color(0.98, 0.98, 0.73))  # центр                    
                self.path = Line(points=(sunX+rad01*Ra*math.cos(alf), sunY+rad01*Ra*math.sin(alf),
                                        sunX+rad02*Ra*math.cos(bet2), sunY+rad02*Ra*math.sin(bet2)), 
                                        color=Color(0,1,0), width=2)  # траектория ракеты
                self.obj_start = Ellipse(pos=(sunX+rad02*Ra*math.cos(bet1)-10, sunY+rad02*Ra*math.sin(bet1)-10), 
                                         size=(20, 20), color=Color(1, 0, 0))  # координаты старта объекта
                self.obj_start_a = Ellipse(pos=(sunX+rad02*Ra*math.cos(bet1)-9, sunY+rad02*Ra*math.sin(bet1)-9), 
                                           size=(18, 18), color=Color(0, 0.05, 0.1))  # координаты старта объекта (заливка)
                self.finish = Ellipse(pos=(sunX+rad02*Ra*math.cos(bet2)-10, sunY+rad02*Ra*math.sin(bet2)-10), 
                                      size=(20, 20), color=Color(1, 0, 0))  # координаты финиша объекта и ракеты
                self.rocket_start = Ellipse(pos=(sunX+rad01*Ra*math.cos(alf)-10, sunY+rad01*Ra*math.sin(alf)-10), 
                                            size=(20, 20), color=Color(0, 0, 1))  # координаты старта ракеты
            except:
                pass


    def stop_animation(self):
        if hasattr(self, 'anim_event') and self.anim_event:
            self.anim_event.cancel()
            self.anim_event = None

    def animate_path(self):
        self.stop_rocket_animation()
        """Анимация полёта: планета движется по орбите, ракета летит по прямой."""
        self.stop_animation()
        self.pathed()                          # рассчитываем траекторию (глоб. переменные)
        if 'Проверьте' in self.lbl_l1.text:    # ошибка ввода
            return
        self.draw_path(for_animation=True)     # рисуем статичный фон (орбиты, оси, точки)
        self.finish.pos = (0, 0)               # убираем статичный финиш (красная точка)
        self.path.points = []                  # скрываем зелёную линию траектории на время анимации


        # параметры, совпадающие с draw_path
        self.anim_sunX = self.sunX
        self.anim_sunY = self.sunY
        self.anim_Ra   = self.Ra
        self.anim_bet2 = bet1 + t02 * 6.28 / t00   # развёрнутый угол (без %)
        self.anim_t = 0.0
        self.anim_duration = 8.0               # секунд; можно поменять

        # динамические объекты рисуем ПОВЕРХ статичного чертежа
        with self.canvas.after:
            Color(0.2, 0.7, 1)                 # голубой — ракета
            self.rocket_dot = Ellipse(size=(24, 24))
            Color(1, 0.5, 0)                   # оранжевый — движущаяся планета
            self.planet_dot = Ellipse(size=(22, 22))
            Color(1, 1, 0)                     # жёлтый — след ракеты
            self.trail = Line(points=[], width=2)

        self._update_frame(0.0)                # стартовое положение
        self.anim_event = Clock.schedule_interval(self._anim_step, 1 / 60)

    def _anim_step(self, dt):
        self.anim_t += dt
        progress = min(self.anim_t / self.anim_duration, 1.0)
        self._update_frame(progress)
        if progress >= 1.0:
            self.stop_animation()              # остановились в точке встречи

    def _update_frame(self, progress):
        sunX, sunY, Ra = self.anim_sunX, self.anim_sunY, self.anim_Ra

        # планета: угол линейно меняется от bet1 до bet2
        planet_angle = bet1 + (self.anim_bet2 - bet1) * progress
        px = sunX + rad02 * Ra * math.cos(planet_angle)
        py = sunY + rad02 * Ra * math.sin(planet_angle)

        # Земля (старт) неподвижна в этой модели
        ex = sunX + rad01 * Ra * math.cos(alf)
        ey = sunY + rad01 * Ra * math.sin(alf)

        # точка встречи = конечная позиция планеты
        fx = sunX + rad02 * Ra * math.cos(self.anim_bet2)
        fy = sunY + rad02 * Ra * math.sin(self.anim_bet2)

        # ракета летит по прямой
        rx = ex + (fx - ex) * progress
        ry = ey + (fy - ey) * progress

        self.rocket_dot.pos = (rx - 12, ry - 12)
        self.planet_dot.pos = (px - 11, py - 11)
        self.trail.points  = [ex, ey, rx, ry]


    # стираем траекторию
    def clear_path(self):
        self.stop_rocket_animation()
        self.stop_animation()
        with self.canvas.after:
            self.canvas.after.clear()


    # чертим ракету
    # чертим ракету (анимация в стиле turtle)
    def draw_rocket(self):
        self.stop_animation()          # останавливаем анимацию траектории
        self.stop_rocket_animation()   # останавливаем предыдущую анимацию ракеты
        with self.canvas.after:
            self.canvas.after.clear()
        try:
            centX = 550
            centY = 200
            line_width = 1
            con_h  = int(self.con_h.text)
            con_w  = int(self.con_w.text)
            h3     = int(self.h3.text)
            h2     = int(self.h2.text)
            h1     = int(self.h1.text)
            side_h = int(self.side_h.text)
            side_w = int(self.side_w.text)
            n_dus  = int(self.n_dus.text)
        except:
            return   # некорректный ввод — молча выходим

    # Список полилиний (последовательностей точек, как цепочки goto в turtle).
    # Каждая полилиния замыкается последней точкой = первой (как в turtle).
        shapes = []

    # 1 ступень
        shapes.append([
            (centX, centY),
            (centX + con_w*0.7, centY),
            (centX + con_w*0.7, centY + h1*0.9),
            (centX + con_w*0.6, centY + h1),
            (centX - con_w*0.6, centY + h1),
            (centX - con_w*0.7, centY + h1*0.9),
            (centX - con_w*0.7, centY),
            (centX, centY),
        ])
    # 2 ступень
        shapes.append([
            (centX, centY + h1),
            (centX + con_w*0.6, centY + h1),
            (centX + con_w*0.6, centY + h1 + h2*0.9),
            (centX + con_w*0.5, centY + h1 + h2),
            (centX - con_w*0.5, centY + h1 + h2),
            (centX - con_w*0.6, centY + h1 + h2*0.9),
            (centX - con_w*0.6, centY + h1),
            (centX, centY + h1),
        ])
    # 3 ступень
        shapes.append([
            (centX, centY + h1 + h2),
            (centX + con_w*0.5, centY + h1 + h2),
            (centX + con_w*0.5, centY + h1 + h2 + h3),
            (centX - con_w*0.5, centY + h1 + h2 + h3),
            (centX - con_w*0.5, centY + h1 + h2),
            (centX, centY + h1 + h2),
        ])
    # обтекатель
        shapes.append([
            (centX, centY + h1 + h2 + h3),
            (centX + con_w*0.5, centY + h1 + h2 + h3),
            (centX + con_w*0.6, centY + h1 + h2 + h3 + con_h*0.1),
            (centX + con_w*0.6, centY + h1 + h2 + h3 + con_h*0.5),
            (centX,             centY + h1 + h2 + h3 + con_h),
            (centX - con_w*0.6, centY + h1 + h2 + h3 + con_h*0.5),
            (centX - con_w*0.6, centY + h1 + h2 + h3 + con_h*0.1),
            (centX - con_w*0.5, centY + h1 + h2 + h3),
        ])
    # левый боковой ускоритель
        shapes.append([
            (centX - con_w*0.7,               centY),
            (centX - con_w*0.7 - side_w,      centY),
            (centX - con_w*0.7 - side_w,      centY + side_h*0.8),
            (centX - con_w*0.7 - side_w*0.5,  centY + side_h),
            (centX - con_w*0.7,               centY + side_h*0.8),
            (centX - con_w*0.7,               centY),
        ])
    # правый боковой ускоритель
        shapes.append([
            (centX + con_w*0.7,               centY),
            (centX + con_w*0.7 + side_w,      centY),
            (centX + con_w*0.7 + side_w,      centY + side_h*0.8),
            (centX + con_w*0.7 + side_w*0.5,  centY + side_h),
            (centX + con_w*0.7,               centY + side_h*0.8),
            (centX + con_w*0.7,               centY),
        ])
    # левое сопло бокового ускорителя
        shapes.append([
            (centX - con_w*0.7 - side_w*0.5,  centY),
            (centX - con_w*0.7 - side_w*0.3,  centY - h1*0.2),
            (centX - con_w*0.7 - side_w*0.7,  centY - h1*0.2),
            (centX - con_w*0.7 - side_w*0.5,  centY),
        ])
    # правое сопло бокового ускорителя
        shapes.append([
            (centX + con_w*0.7 + side_w*0.5,  centY),
            (centX + con_w*0.7 + side_w*0.3,  centY - h1*0.2),
            (centX + con_w*0.7 + side_w*0.7,  centY - h1*0.2),
            (centX + con_w*0.7 + side_w*0.5,  centY),
        ])
    # средние сопла (n_dus штук)
        for i_dus in range(1, n_dus + 1):
            px = centX - con_w*0.6 + (con_w*1.2/(n_dus+1))*i_dus
            shapes.append([
                (px,            centY),
                (px - side_w*0.3, centY - h1*0.2),
                (px + side_w*0.3, centY - h1*0.2),
                (px,            centY),
            ])
    # левое крыло (открытая полилиния, как в turtle)
        shapes.append([
            (centX - con_w*0.5, centY + h1 + h2 + h3*0.3),
            (centX - con_w*0.7, centY + h1 + h2 + h3*0.3),
            (centX - con_w*0.5, centY + h1 + h2 + h3*0.6),
        ])
    # правое крыло
        shapes.append([
            (centX + con_w*0.5, centY + h1 + h2 + h3*0.3),
            (centX + con_w*0.7, centY + h1 + h2 + h3*0.3),
            (centX + con_w*0.5, centY + h1 + h2 + h3*0.6),
        ])
    # иллюминатор — окружность, аппроксимированная 24 сегментами
        icx = centX
        icy = centY + h1 + h2 + h3 + con_h*0.3
        ir  = con_w*0.2
        N = 24
        circle_pts = []
        for k in range(N + 1):
            a = 2*math.pi*k/N
            circle_pts.append((icx + ir*math.cos(a), icy + ir*math.sin(a)))
        shapes.append(circle_pts)

    # Один общий белый цвет на весь чертёж
        with self.canvas.after:
            Color(1, 1, 1)

    # Запускаем пошаговую отрисовку
        self._rocket_shapes = shapes
        self._rocket_shape_idx = 0
        self._rocket_pt_idx = 0
        self._rocket_current_line = None
        name = (self.rocket_name.text or '').strip() or 'KARFAGEO'
        self._rocket_name_params = (centX, centY, h1, name)

        self._rocket_shapes = shapes
        self._rocket_shape_idx = 0
        self._rocket_pt_idx = 0
        self._rocket_current_line = None
        self.rocket_event = Clock.schedule_interval(self._rocket_anim_step, 0.1)  # сек/сегмент

    def _rocket_anim_step(self, dt):
    # Все полилинии нарисованы — останавливаемся
        if self._rocket_shape_idx >= len(self._rocket_shapes):
            try:
                self._draw_rocket_name(*self._rocket_name_params)
            except Exception as e:
                print('Ошибка отрисовки названия:', e)
            finally:
                self.rocket_event = None
            return False

        pts = self._rocket_shapes[self._rocket_shape_idx]

        if self._rocket_current_line is None:
        # Начало новой полилинии — создаём Line с одной точкой (сегмент пока невидим)
            with self.canvas.after:
                self._rocket_current_line = Line(
                    points=[pts[0][0], pts[0][1]], width=1)
            self._rocket_pt_idx = 1
        else:
        # Добавляем следующую точку → появляется новый сегмент
            if self._rocket_pt_idx < len(pts):
                p = pts[self._rocket_pt_idx]
                new_pts = list(self._rocket_current_line.points) + [p[0], p[1]]
                self._rocket_current_line.points = new_pts
                self._rocket_pt_idx += 1

    # Полилиния закончена — переходим к следующей
        if self._rocket_pt_idx >= len(pts):
            self._rocket_shape_idx += 1
            self._rocket_pt_idx = 0
            self._rocket_current_line = None

        return True

    def _draw_rocket_name(self, centX, centY, h1, name):
        """Рисует название вертикально (столбиком), как r.write('S\\nI\\nR\\nI\\nU\\nS') в turtle."""
        if not name:
            return
    # Размер шрифта подбираем под высоту 1-й ступени
        font_size = max(10, int(h1 * 0.13))
        line_h = font_size * 1.1
        text_h = line_h * len(name)

    # Если имя длинное — уменьшаем шрифт, чтобы влезло в ступень
        if text_h > h1 * 0.85:
            scale = (h1 * 0.85) / text_h
            font_size = max(8, int(font_size * scale))
            line_h = font_size * 1.1
            text_h = line_h * len(name)

    # Центрируем блок по вертикали внутри 1-й ступени
        start_y = centY + (h1 - text_h) / 2

        for i, ch in enumerate(name):
            if ch == ' ':
                continue
            lbl = CoreLabel(text=ch, font_size=font_size, color=(1, 1, 1, 1))
            lbl.refresh()
            tex = lbl.texture
            with self.canvas.after:
                Color(1, 1, 1, 1)
                Rectangle(
                    texture=tex,
                    pos=(centX - tex.size[0] / 2,
                     start_y + text_h - (i + 1) * line_h
                     + (line_h - tex.size[1]) / 2),
                    size=tex.size)


    def stop_rocket_animation(self):
        if hasattr(self, 'rocket_event') and self.rocket_event:
            self.rocket_event.cancel()
            self.rocket_event = None


    # стираем ракету
    def clear_rocket(self):
        self.stop_animation() 
        self.stop_rocket_animation() 
        with self.canvas.after:
            self.canvas.after.clear()

    # параметры орбит
    def circum(self):
        try:
            rad = float(self.rad.text)
            orb = round(rad*3.12*2)  # длина орбиты объекта
            self.lbl_orb.text = '   '+str('{0:,}'.format(orb).replace(',', ' '))+' млн км.'
        except:
            self.lbl_orb.text = 'Проверьте ввод.'

    # скорость из длины орбиты и периода обращения
    def vel0(self):
        try:
            if self.period0_time.text == 'час':
                v0 = round(((int(self.rad.text) * 2 * 3.14 * 1_000_000) / (int(self.period0.text) * 3600)),1)
            elif self.period0_time.text == 'сут':
                v0 = round(((int(self.rad.text) * 2 * 3.14 * 1_000_000) / (int(self.period0.text) * 3600 * 24)),1)
            elif self.period0_time.text == 'год':
                v0 = round(((int(self.rad.text) * 2 * 3.14 * 1_000_000) / (int(self.period0.text) * 3600 * 24 * 365)),1)
            self.lbl_v0.text = '    '+str('{0:,}'.format(v0).replace(',', ' ')) + ' км/сек'
        except:
            self.lbl_v0.text = '    Проверьте ввод.'

    # перевод км/сек в другие единицы
    def vel3(self):
        try:
            v3_sec = int(self.v3_sec.text)
            v3 = self.spn_v3.text
            v3_dict = {'км/час': 1, 'км/сут': 24, 'км/год': 24*365}
            if v3 in v3_dict:
                i_v3 = v3_dict[v3]
            self.lbl_v3.text = '    '+str('{0:,}'.format(round(float(v3_sec)*3600*i_v3)).replace(',', ' '))+' '+str(v3)
        except:
            self.lbl_v3.text = '    Проверьте ввод.'

    # перевод астрономические единиц в км
    def ae(self):
        try:
            ae = round(float(self.ae0.text) * 150)
            self.lbl_ae.text = '    '+str('{0:,}'.format(ae).replace(',', ' '))+' млн км'
        except:
            self.lbl_ae.text = '    Проверьте ввод.'

    # теорема Пифагора
    def pifagor(self):
        try:
            gipot = round(((int(self.cat1.text))**2 + (int(self.cat2.text))**2)**0.5)
            self.lbl_gipot.text = '    '+str('{0:,}'.format(gipot).replace(',', ' '))
        except:
            self.lbl_gipot.text = '     Проверьте ввод.'

    # стоимость полёта
    def on_start_select(self):
        self.lbl_start.text = 'Ваш старт: '+self.spn_start.text

    def on_destination_select(self):
        self.lbl_destination.text = 'Ваша цель: '+self.spn_destination.text    

    def on_side_select(self):
        self.lbl_side.text = 'Стороны от центра: '+self.spn_side.text

    def on_tariff_select(self):
        self.lbl_tariff.text = 'Тариф: '+self.spn_tariff.text

    def on_passengers_select(self):
        self.lbl_passengers.text = 'Число пассажиров: '+self.spn_passengers.text

    def on_cargo_select(self):
        self.lbl_cargo.text = 'Число тонн груза: '+self.spn_cargo.text

    def priced(self):
        try:
            s = self.spn_start.text  # стартовый объект
            d = self.spn_destination.text  # объект назначения
            sun_dict = {'Земля': 150, 'Луна': 149, 'Меркурий': 58, 'Венера': 108, 'Марс': 228, 'Веста': 353, 'Церера': 414, 'Ио': 778, 'Европа': 778, 
                        'Ганимед': 778, 'Каллисто': 778,  'Титан': 1430, 'Титания': 2877, 'Тритон': 4503, 'Плутон': 5900, 
                        'Эрида': 10200}   # полуоси объектов
            earth_dict = {'Земля': 0, 'Луна': 1}
            jupiter_dict = {'Ио': 1, 'Европа': 2, 'Ганимед': 3, 'Каллисто': 4}

            if s in earth_dict and d in earth_dict:  # если старт и финиш в локальной системе Земли
                i_s = earth_dict[s]
                i_d = earth_dict[d]
            elif s in jupiter_dict and d in jupiter_dict:  # если старт и финиш в локальной системе Юпитера
                i_s = jupiter_dict[s]
                i_d = jupiter_dict[d]
            elif s and d in sun_dict:
                i_s = sun_dict[s]
                i_d = sun_dict[d]
                
            side = self.spn_side.text  # сторона относительно центра
            t = self.spn_tariff.text
            t_dict = {'простой': 1, 'быстрый': 2, 'супербыстрый': 3}  # коэффициенты тарифа
            if t in t_dict:
                i_t = t_dict[t]
            p = int(self.spn_passengers.text)  # количество пассажиров
            c = int(self.spn_cargo.text)  # масса груза в тоннах
            rub = 100_000  # рублей за единичный коэффициент
            if side == 'одна':
                delta_d_s = abs(i_d - i_s)
            else:
                delta_d_s = abs(i_d + i_s)
            price = delta_d_s * p * c * i_t * rub  # без разделения на триады
            price2 = '{0:,}'.format(price).replace(',', ' ')  # с разделением на триады      
            self.lbl_price.text = price2
        except:
            self.lbl_price.text = 'Проверьте ввод.'

    
class OurFlightApp(App):
    def build(self):
        return Container()
        

if __name__ == '__main__':
    OurFlightApp().run()
