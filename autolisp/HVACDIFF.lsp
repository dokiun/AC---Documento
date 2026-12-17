;;; 72 supply diffusers, 36 return grilles, 18 exhaust grilles.
(defun hv:flow (red id / found)
  (setq found nil)
  (foreach r hv:data-ducts
    (if (and (= (car r) red) (= (cadr r) id)) (setq found (nth 2 r))))
  found)

(defun hv:terminal (kind key level p flow / q s size layer)
  (setq q (hv:xy level p)
        s (distance (hv:xy level '(0 0)) (hv:xy level '(1 0)))
        layer (if (= kind "D") "HVAC_TERM" (if (= kind "R") "HVAC_R1" "HVAC_EX"))
        size (if (= kind "D") 0.60 0.50))
  (hv:rect (strcat "TERMINAL|" kind "|" key) layer q (* size s) (* size s) 0.0)
  (hv:text (strcat "TERMINALNO|" kind "|" key) (hv:point q 0.0)
           (strcat kind "-" key " " (rtos flow 2 0) " L/s") 0.16))

(defun hv:room-duct (red id n level a b width)
  (hv:duct-segment red (strcat "ROOM-" id "-" n) 1 a b width level))

(defun hv:room-terminals (id level cx cy lab / sup ret q x y i p r1 r2 sx ry sw rw)
  (setq sup (if lab "S1" "S2") ret (if lab "R1" "R2")
        q (hv:flow sup id))
  (if q
    (progn
      ;; Rectangular orthogonal branches replace the former diagonal X takeoffs.
      ;; Widths are nominal plan widths; final fittings require shop coordination.
      (setq sw (if lab 300.0 350.0) rw (if lab 250.0 300.0))
      (hv:room-duct sup id "SPINE" level
                    (list cx (if (= level "P1") 6.2 (- cy 2.0)))
                    (list cx (+ cy 2.0)) sw)
      (foreach y (list (- cy 2.0) (+ cy 2.0))
        (hv:room-duct sup id (strcat "L-" (rtos y 2 2)) level
                      (list (- cx 1.7) y) (list cx y) sw)
        (hv:room-duct sup id (strcat "R-" (rtos y 2 2)) level
                      (list cx y) (list (+ cx 1.7) y) sw))
      (setq i 1)
      (foreach x (list (- cx 1.7) (+ cx 1.7))
        (foreach y (list (- cy 2.0) (+ cy 2.0))
          (setq p (list x y))
          (hv:terminal "D" (strcat id "-" (itoa i)) level p (/ q 4.0))
          (setq i (1+ i))))
      (setq sx (if (= level "P1") 1.7 1.5)
            ry (if (= level "P1") 10.8 (if (> cy 20.0) (- cy 2.8) (+ cy 2.8)))
            r1 (list (- cx sx) ry)
            r2 (list (+ cx sx) ry))
      (hv:terminal "R" (strcat id "-1") level r1 (/ q 2.0))
      (hv:terminal "R" (strcat id "-2") level r2 (/ q 2.0))
      (hv:room-duct ret id "R-STEM" level
                    (list cx (if (> cy 20.0) 27.0 (if (= level "P1") 7.6 6.0)))
                    (list cx ry) rw)
      (hv:room-duct ret id "R-L" level (list (- cx sx) ry) (list cx ry) rw)
      (hv:room-duct ret id "R-R" level (list cx ry) (list (+ cx sx) ry) rw)
      (if lab (hv:terminal "E" (strcat id "-1") level
                           (list cx (if (> cy 20.0) (- cy 3.0) (+ cy 3.0))) 182.0)))))

(defun c:HVACDIFF (/ i xs id cy lab)
  (if (hv:ready)
    (progn
      (setq xs '(3.72 14.56 22.12 34.06 41.62 53.56 61.12 71.96) i 1)
      (repeat 16
        (setq cx (nth (rem (1- i) 8) xs)
              cy (if (<= i 8) 5.35 28.25)
              lab (not (or (= i 4) (= i 5)))
              id (if lab (strcat "P2-L" (if (< i 10) "0" "") (itoa (if (< i 4) i (if (< i 6) 0 (- i 2)))))
                   (strcat "P2-C" (itoa (- i 3)))))
        ;; South row all laboratories, numbering L07-L14.
        (if (> i 8) (setq id (strcat "P2-L" (if (< (- i 2) 10) "0" "") (itoa (- i 2))) lab T))
        (hv:room-terminals id "P2" cx cy lab)
        (setq i (1+ i)))
      (hv:room-terminals "P1-C1" "P1" 19.84 8.5 nil)
      (hv:room-terminals "P1-C2" "P1" 55.84 8.5 nil)
      (hv:terminal "E" "P1-S1-1" "P1" '(10.0 6.0) 157.5)
      (hv:terminal "E" "P1-S1-2" "P1" '(12.0 6.0) 157.5)
      (hv:terminal "E" "P1-S2-1" "P1" '(63.5 6.0) 157.5)
      (hv:terminal "E" "P1-S2-2" "P1" '(66.0 6.0) 157.5)
      (prompt "\nHVACDIFF: simbolos y caudales de difusores/rejillas procesados."))
    (prompt "\nHVACDIFF: ejecute HVACCAL primero."))
  (princ))
(defun c:HVACFIXP1 (/ ss i e key removed)
  ;; Move only the generated room branches and terminals of P1-C1/C2.
  ;; Calculated approach ducts, P2 and roof entities remain untouched.
  (if (hv:ready)
    (progn
      (setq ss (ssget "_X" '((8 . "HVAC_*") (410 . "Model"))) i 0 removed 0)
      (if ss (while (< i (sslength ss))
        (setq e (ssname ss i) key (hv:xkey e))
        (if (or (wcmatch key "DUCT|*|ROOM-P1-C*")
                (wcmatch key "FILL|DUCT|*|ROOM-P1-C*")
                (wcmatch key "TERMINAL|D|P1-C*,TERMINAL|R|P1-C*")
                (wcmatch key "TERMINALNO|D|P1-C*,TERMINALNO|R|P1-C*")
                (wcmatch key "BLADE|TERMINAL|D|P1-C*,BLADE|TERMINAL|R|P1-C*"))
          (progn (entdel e) (setq removed (1+ removed))))
        (setq i (1+ i))))
      (hv:room-terminals "P1-C1" "P1" 19.84 8.5 nil)
      (hv:room-terminals "P1-C2" "P1" 55.84 8.5 nil)
      (c:HVACSTYLE)
      (prompt (strcat "\nHVACFIXP1: " (itoa removed)
                      " entidades de terminales/ramales P1 sustituidas.")))
    (prompt "\nHVACFIXP1: abra la copia de trabajo primero."))
  (princ))
(prompt "\nHVACDIFF cargado.") (princ)
