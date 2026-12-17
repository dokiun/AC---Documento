;;; Duct runs from the calculated 112-segment schedule.
(defun hv:duct-segment (red id idx a b w level / va vb len nx ny off p1 p2 p3 p4 key)
  (setq va (hv:xy level a) vb (hv:xy level b)
        len (distance va vb) key (strcat "DUCT|" red "|" id "|" (itoa idx)))
  (if (> len 1e-6)
    (progn
      (setq nx (/ (- (cadr vb) (cadr va)) len)
            ny (/ (- (car va) (car vb)) len)
            off (* 0.5 (/ w 1000.0) (distance (hv:xy level '(0 0)) (hv:xy level '(1 0)))))
      (setq p1 (list (+ (car va) (* nx off)) (+ (cadr va) (* ny off)) 0.0)
            p2 (list (+ (car vb) (* nx off)) (+ (cadr vb) (* ny off)) 0.0)
            p3 (list (- (car vb) (* nx off)) (- (cadr vb) (* ny off)) 0.0)
            p4 (list (- (car va) (* nx off)) (- (cadr va) (* ny off)) 0.0))
      (hv:poly key (hv:segment-layer red) (list p1 p2 p3 p4) T)
      (hv:line (strcat key "|AXIS") "HVAC_CAL" (hv:point va 0.0) (hv:point vb 0.0)))))

(defun hv:plan-runpoints (red id pts)
  ;; At P2 the four first runs are vertical roof penetrations, not ducts outside
  ;; the northern facade. Preserve the calculated rows in the schedule.
  (cond
    ((or (= id "S1-00") (= id "R1-00")) nil)
    ((= id "S1-N0") '((27 0.6) (27 2)))
    ((= id "S1-S0") '((27 0.6) (37.8 0.6) (37.8 31.6) (3.72 31.6)))
    ((= id "R1-N0") '((39.8 0.6) (39.8 7.7)))
    ((= id "R1-S0") '((39.8 0.6) (39.8 25.4) (3.7 25.4)))
    ((= id "S2-00") '((32.5 0.6) (32.5 3.7)))
    ((= id "R2-00") '((34.5 0.6) (34.5 5.1) (43 5.1)))
    (T pts)))

(defun hv:duct-row (row / red id q w h pts lev idx p next mid start)
  (setq red (nth 0 row) id (nth 1 row) q (nth 2 row) w (nth 3 row)
        h (nth 4 row) pts (nth 7 row)
        lev (hv:network-level red id)
        pts (hv:plan-runpoints red id (hv:runpoints red id pts)) idx 1
        start (car pts))
  (while (and pts (cdr pts))
    (hv:duct-segment red id idx (car pts) (cadr pts) w lev)
    (setq idx (1+ idx) pts (cdr pts)))
  (setq mid (if start (hv:xy lev start)))
  (if (and mid (not (hv:has (strcat "DUCTNOTE|" red "|" id))))
    (hv:text (strcat "DUCTNOTE|" red "|" id)
             (hv:point mid 0.0)
             (strcat id "  " (itoa (fix w)) "x" (itoa (fix h)) " mm  " (rtos q 2 0) " L/s")
             0.22)))

(defun c:HVACDUCT (/ row n)
  (if (hv:ready)
    (progn (setq n 0)
      (foreach row hv:data-ducts (hv:duct-row row) (setq n (1+ n)))
      (foreach mark '(("S1" 27) ("S2" 32.5) ("R2" 34.5) ("R1" 39.8))
        (hv:circle (strcat "RISER|" (car mark)) "HVAC_ACCESS"
                   (hv:point (hv:xy "P2" (list (cadr mark) 0.6)) 0.0) 0.45))
      (prompt (strcat "\nHVACDUCT: " (itoa n) " tramos procesados. Se dibujaron contornos 2D y ejes por segmento.")))
    (prompt "\nHVACDUCT: ejecute HVACCAL en la copia de trabajo."))
  (princ))

(prompt "\nHVACDUCT cargado.") (princ)
