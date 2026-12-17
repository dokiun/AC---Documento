;;; Roof coordination diagram. Envelopes are reservations, not certified footprints.
;;; This plan is placed beside P2 in model space and has its own paper-space sheet.
(defun hv:roof-pt (p)
  (hv:point (hv:xy "P2" (list (+ 95.0 (car p)) (cadr p))) 0.0))

(defun hv:roof-path (key layer pts / red w i work)
  (setq red (cond ((= layer "HVAC_S1") "S1") ((= layer "HVAC_R1") "R1")
                  ((= layer "HVAC_S2") "S2") ((= layer "HVAC_R2") "R2")
                  ((= layer "HVAC_EX") "EX") (T nil)))
  (if red
    (progn
      (setq w (cond ((= red "S1") 1000.0) ((= red "R1") 900.0)
                    ((= red "S2") 600.0) ((= red "R2") 600.0) (T 450.0))
            i 1 work pts)
      (while (cdr work)
        (hv:duct-segment red (strcat "ROOF-" key) i
          (list (+ 95.0 (caar work)) (cadar work))
          (list (+ 95.0 (caadr work)) (cadadr work)) w "P2")
        (setq work (cdr work) i (1+ i))))
    (hv:poly (strcat "ROOF|" key) layer (mapcar 'hv:roof-pt pts) nil)))

(defun hv:roof-box (key cx cy w h label / p s)
  (setq p (hv:roof-pt (list cx cy))
        s (distance (hv:roof-pt '(0 0)) (hv:roof-pt '(1 0))))
  (hv:rect (strcat "ROOF|EQ|" key) "HVAC_EQUIP" p (* w s) (* h s) 0.0)
  (hv:text (strcat "ROOF|EQNOTE|" key)
           (hv:roof-pt (list (- cx (/ w 2.0) -0.2) cy)) label 0.25))

(defun hv:roof-label (key xy label height)
  (hv:text (strcat "ROOF|NOTE|" key) (hv:roof-pt xy) label height))

(defun hv:roof-pump ()
  ;; Centrifugal pump in plan: volute, impeller/flow triangle, motor and ports.
  (hv:circle "ROOF|EQ|PUMP" "HVAC_EQUIP" (hv:roof-pt '(54 9.2)) 1.15)
  (hv:circle "ROOF|PUMP|IMPELLER" "HVAC_EQUIP" (hv:roof-pt '(54 9.2)) 0.62)
  (hv:poly "ROOF|PUMP|FLOW" "HVAC_EQUIP"
    (mapcar 'hv:roof-pt '((53.65 8.95) (54.35 9.2) (53.65 9.45))) T)
  (hv:rect "ROOF|PUMP|MOTOR" "HVAC_EQUIP" (hv:roof-pt '(54 11.0)) 1.2 1.0 0.0)
  (hv:roof-label "PUMP" '(50.0 12.2) "P-01 BOMBA CENTRIFUGA | 14.15 L/s @ 150 kPa" 0.23))

(defun c:HVACROOF ()
  (if (hv:ready)
    (progn
      (hv:poly "ROOF|PERIMETER" "HVAC_ACCESS"
        (mapcar 'hv:roof-pt '((0 0) (76 0) (76 34) (0 34))) T)
      (hv:roof-label "TITLE" '(1 32.7) "CUBIERTA +7.80 m | IMPLANTACION Y CONEXIONES HVAC" 0.48)
      (hv:roof-label "NORTH" '(70 2.8) "NORTE ^" 0.32)
      ;; Service platform and clear access strip are design reservations.
      (hv:poly "ROOF|PLATFORM" "HVAC_ACCESS"
        (mapcar 'hv:roof-pt '((4 4) (72 4) (72 21) (4 21))) T)
      (hv:roof-label "PLATFORM" '(5 20.5) "PLATAFORMA TECNICA" 0.23)
      (hv:poly "ROOF|ACCESS" "HVAC_ACCESS"
        (mapcar 'hv:roof-pt '((5 22) (71 22) (71 25) (5 25))) T)
      (hv:roof-label "ACCESS" '(6 23.5) "FRANJA DE ACCESO Y MANTENIMIENTO" 0.26)
      (hv:roof-box "UTA01" 14 9.2 8 5 "UTA-01 | 9564 L/s")
      (hv:roof-box "UTA02" 27 9.2 6 4 "UTA-02 | 2898 L/s")
      (hv:roof-box "CHILLER" 43 9.2 7 5 "CH-01 | 30RB-110")
      (hv:roof-pump)
      (hv:roof-box "EXLN" 65 8.0 3 3 "EX-LN | 1092 L/s")
      (hv:roof-box "EXLS" 65 11.5 3 3 "EX-LS | 1456 L/s")
      ;; Duct/shaft interfaces are separate supply, return and extraction routes.
      (hv:roof-path "S1" "HVAC_S1" '((14 6.7) (14 3.2) (27 3.2) (27 2.5)))
      (hv:roof-path "R1" "HVAC_R1" '((11 6.7) (11 3.8) (39.8 3.8) (39.8 2.5)))
      (hv:roof-path "S2" "HVAC_S2" '((29 7.2) (29 4.2) (32.5 4.2) (32.5 2.5)))
      (hv:roof-path "R2" "HVAC_R2" '((24 7.2) (24 4.8) (34.5 4.8) (34.5 2.5)))
      (hv:roof-box "SHAFT-S1" 27 1.5 2.4 2.0 "S1")
      (hv:roof-box "SHAFT-S2R2" 33.5 1.5 4.2 2.0 "S2/R2")
      (hv:roof-box "SHAFT-R1" 39.8 1.5 2.4 2.0 "R1")
      (hv:circle "ROOF|PEN|S1" "HVAC_ACCESS" (hv:roof-pt '(27 0.6)) 0.22)
      (hv:circle "ROOF|PEN|S2" "HVAC_ACCESS" (hv:roof-pt '(32.5 0.6)) 0.22)
      (hv:circle "ROOF|PEN|R2" "HVAC_ACCESS" (hv:roof-pt '(34.5 0.6)) 0.22)
      (hv:circle "ROOF|PEN|R1" "HVAC_ACCESS" (hv:roof-pt '(39.8 0.6)) 0.22)
      (hv:roof-label "SHAFTS" '(24 27.5) "PENETRACIONES COINCIDENTES CON P2: X=27 / 32.5 / 34.5 / 39.8 m, Y=0.6 m" 0.22)
      (hv:roof-path "EXLN" "HVAC_EX" '((66.5 8.0) (73 8.0)))
      (hv:roof-path "EXLS" "HVAC_EX" '((66.5 11.5) (73 11.5)))
      (hv:roof-label "EXOUT" '(58 17.8) "DESCARGAS AL ESTE, SEPARADAS DE TOMAS OA" 0.22)
      (hv:roof-path "OA01" "HVAC_ACCESS" '((10 9.2) (6 9.2) (6 4)))
      (hv:roof-path "OA02" "HVAC_ACCESS" '((24 9.2) (20 9.2) (20 4)))
      (hv:roof-label "OA" '(7 3.4) "TOMAS DE AIRE EXTERIOR" 0.22)
      ;; Chilled water AF/AR 7/12 C. Pumps, valves and flexible joints are shown schematically.
      (hv:roof-path "AF-COMUN" "HVAC_AFL" '((46.5 9.2) (52.85 9.2)))
      (hv:roof-path "AF-UTA01" "HVAC_AFL" '((55.15 9.2) (57 9.2) (57 18) (14 18) (14 11.7)))
      (hv:roof-path "AF-UTA02" "HVAC_AFL" '((27 18) (27 11.2)))
      (hv:roof-path "AR-COMUN" "HVAC_AFR" '((43 11.7) (43 19) (24 19)))
      (hv:roof-path "AR-UTA01" "HVAC_AFR" '((24 19) (10 19) (10 11.7)))
      (hv:roof-path "AR-UTA02" "HVAC_AFR" '((24 11.2) (24 19)))
      (hv:roof-label "PIPE1" '(35 27.0) "AF/AR 7/12 C | comun DN100, UTA-01 DN100, UTA-02 DN50" 0.23)
      (hv:roof-label "PIPE2" '(35 28.2) "P-01: 150 kPa | valvulas, filtro, purga y juntas flexibles" 0.22)
      (hv:circle "ROOF|VALVE|UTA01" "HVAC_AFL" (hv:roof-pt '(14 18)) 0.28)
      (hv:circle "ROOF|VALVE|UTA02" "HVAC_AFL" (hv:roof-pt '(27 18)) 0.28)
      (hv:circle "ROOF|VALVE|PUMP" "HVAC_AFL" (hv:roof-pt '(52.85 9.2)) 0.28)
      (hv:roof-label "SYSTEM" '(2 29.5)
        "BANCADAS | ANTIVIBRATORIOS | DRENAJES | AISLAMIENTO EXTERIOR" 0.22)
      (prompt "\nHVACROOF: cubierta, UTA, chiller, bomba, extraccion y conexiones esquematicas generadas."))
    (prompt "\nHVACROOF: ejecute HVACALL sobre la copia primero."))
  (princ))
(prompt "\nHVACROOF cargado.") (princ)
