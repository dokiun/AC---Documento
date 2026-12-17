;;; AC---Documento | Shared, pure AutoLISP drawing utilities.
;;; All generated objects are on HVAC_* layers and tagged HVACGEN.
(vl-load-com)
(setq hv:version "0.1.0" hv:cal-p1 nil hv:cal-p2 nil)

(defun hv:require-copy (/ nm)
  (setq nm (strcase (getvar "DWGNAME")))
  (if (or (wcmatch nm "*TRABAJO*") (wcmatch nm "*HVAC*") (wcmatch nm "*COPIA*"))
    T
    (progn (prompt "\nHVAC: abra una COPIA del DWG con TRABAJO, HVAC o COPIA en el nombre.") nil)))

(defun hv:layer (name color ltype /)
  (if (not (tblsearch "LAYER" name))
    (entmake (list '(0 . "LAYER") '(100 . "AcDbSymbolTableRecord")
                   '(100 . "AcDbLayerTableRecord") (cons 2 name)
                   '(70 . 0) (cons 62 color) (cons 6 (if (tblsearch "LTYPE" ltype) ltype "Continuous")))))
  name)

(defun hv:layers ()
  (hv:layer "HVAC_S1" 5 "Continuous")
  (hv:layer "HVAC_R1" 6 "Continuous")
  (hv:layer "HVAC_S2" 4 "Continuous")
  (hv:layer "HVAC_R2" 200 "Continuous")
  (hv:layer "HVAC_EX" 30 "Continuous")
  (hv:layer "HVAC_AFL" 151 "Continuous")
  (hv:layer "HVAC_AFR" 140 "Continuous")
  (hv:layer "HVAC_EQUIP" 2 "Continuous")
  (hv:layer "HVAC_TERM" 4 "Continuous")
  (hv:layer "HVAC_ACCESS" 8 "Continuous")
  (hv:layer "HVAC_TEXT" 7 "Continuous")
  (hv:layer "HVAC_CAL" 9 "Continuous")
  (if (not (tblsearch "APPID" "HVACGEN")) (regapp "HVACGEN"))
  T)

(defun hv:tag (key) (list -3 (list "HVACGEN" (cons 1000 key))))
(defun hv:has (key / s i e x ok)
  (setq s (ssget "_X" '((8 . "HVAC_*") (410 . "Model"))) i 0 ok nil)
  (if s (while (and (< i (sslength s)) (not ok))
    (setq e (ssname s i) x (assoc -3 (entget e '("HVACGEN"))))
    (if (and x (= key (cdr (cadr (cadr x))))) (setq ok T))
    (setq i (1+ i)))) ok)

(defun hv:point (p z) (list (car p) (cadr p) z))
(defun hv:near (a b) (< (abs (- a b)) 0.03))

(defun hv:autoalign (/ a b p q)
  ;; Architectural anchors verified by HVACSCAN on the supplied DWG.
  ;; P1-C1 contour 278FF and P2 north-west pilon 390BB.
  (setq a (handent "278FF") b (handent "390BB"))
  (if (and a b
           (setq p (cdr (assoc 10 (entget a))))
           (setq q (cdr (assoc 10 (entget b))))
           (hv:near (car p) 1583.059856)
           (hv:near (cadr p) -1277.316815)
           (hv:near (car q) 1576.659856)
           (hv:near (cadr q) -1418.049145))
    (progn
      (setq hv:cal-p1 '((1569.219856 -1265.316815 0.0) (1.0 0.0) (0.0 -1.0))
            hv:cal-p2 '((1569.219856 -1418.049145 0.0) (1.0 0.0) (0.0 -1.0)))
      (prompt "\nHVAC: alineacion automatica P1/P2 validada con anclas del DWG.") T)
    (progn (prompt "\nHVAC: anclas de DWG distintas; ejecute HVACCAL manualmente.") nil)))

(defun c:HVACAUTOALIGN () (if (hv:require-copy) (hv:autoalign)) (princ))
(defun hv:calibrate-one (label / a b c v1 v2 det)
  (prompt (strcat "\n" label ": marque en el DWG tres puntos conocidos del plano local del informe."))
  (setq a (getpoint "\nPunto local (0,0): "))
  (if a (setq b (getpoint a "\nPunto local (75.72,0): ")))
  (if b (setq c (getpoint a "\nPunto local (0,33.60): ")))
  (if (and a b c)
    (progn
      (setq v1 (list (/ (- (car b) (car a)) 75.72) (/ (- (cadr b) (cadr a)) 75.72))
            v2 (list (/ (- (car c) (car a)) 33.60) (/ (- (cadr c) (cadr a)) 33.60))
            det (- (* (car v1) (cadr v2)) (* (cadr v1) (car v2))))
      (if (> (abs det) 0.01) (list a v1 v2) (progn (prompt "\nPuntos colineales; calibre de nuevo.") nil)))))

(defun c:HVACCAL ()
  (if (hv:require-copy)
    (progn
      (setq hv:cal-p2 (hv:calibrate-one "P2"))
      (setq hv:cal-p1 (hv:calibrate-one "P1"))
      (if (and hv:cal-p1 hv:cal-p2) (prompt "\nHVAC: P1 y P2 calibrados en esta sesion."))))
  (princ))

(defun hv:xy (level p / c a u v)
  (setq c (if (= level "P1") hv:cal-p1 hv:cal-p2))
  (if c
    (progn (setq a (car c) u (cadr c) v (caddr c))
      (list (+ (car a) (* (car p) (car u)) (* (cadr p) (car v)))
            (+ (cadr a) (* (car p) (cadr u)) (* (cadr p) (cadr v)))))))

(defun hv:ready ()
  (and (hv:require-copy)
       (or (and hv:cal-p1 hv:cal-p2) (hv:autoalign))
       (progn (hv:layers) T)))

(defun hv:line (key layer p q /)
  (if (and p q (not (hv:has key)))
    (entmakex (list '(0 . "LINE") (cons 8 layer) (cons 10 p) (cons 11 q) (hv:tag key)))))

(defun hv:poly (key layer points closed / n first rest)
  (if (and points (> (length points) 1) (not (hv:has key)))
    (progn
      (setq n (length points))
      (entmakex (append (list '(0 . "LWPOLYLINE") '(100 . "AcDbEntity") (cons 8 layer)
                             '(100 . "AcDbPolyline") (cons 90 n)
                             (cons 70 (if closed 1 0)))
                       (mapcar '(lambda (p) (cons 10 (list (car p) (cadr p)))) points)
                       (list (hv:tag key)))))))

(defun hv:circle (key layer p radius /)
  (if (not (hv:has key))
    (entmakex (list '(0 . "CIRCLE") (cons 8 layer) (cons 10 p) (cons 40 radius) (hv:tag key)))))

(defun hv:text (key p value height /)
  (if (not (hv:has key))
    (entmakex (list '(0 . "TEXT") (cons 8 "HVAC_TEXT") (cons 10 p)
                   (cons 40 height) (cons 1 value) (cons 7 "Standard") (hv:tag key)))))

(defun hv:rect (key layer center w h z / x y)
  (setq x (car center) y (cadr center))
  (hv:poly key layer
    (list (list (- x (/ w 2.0)) (- y (/ h 2.0)) z)
          (list (+ x (/ w 2.0)) (- y (/ h 2.0)) z)
          (list (+ x (/ w 2.0)) (+ y (/ h 2.0)) z)
          (list (- x (/ w 2.0)) (+ y (/ h 2.0)) z)) T))

(defun hv:segment-layer (red)
  (cond ((= red "S1") "HVAC_S1") ((= red "R1") "HVAC_R1")
        ((= red "S2") "HVAC_S2") ((= red "R2") "HVAC_R2")
        (T "HVAC_EX")))

(defun hv:network-level (red id)
  (if (or (wcmatch id "P1-*") (wcmatch red "EX-S*")) "P1" "P2"))

(defun hv:runpoints (red id pts /)
  ;; P1 terminal paths include the P2-to-P1 vertical riser as the first point.
  (cond
    ((= red "EX-S1") '((10.84 5.0) (10.84 1.0) (10.84 -2.0)))
    ((= red "EX-S2") '((64.84 5.0) (64.84 1.0) (64.84 -2.0)))
    ((and (= (hv:network-level red id) "P1") (wcmatch id "P1-C*") (> (length pts) 2))
     (cdr pts))
    (T pts)))

(defun hv:display-z (level)
  ;; Drawing plans are separated on the sheet, so entities remain at Z=0.
  0.0)

(defun hv:map-points (level pts)
  (mapcar '(lambda (p) (hv:point (hv:xy level p) (hv:display-z level))) pts))

(prompt "\nHVAC_CORE cargado. Use HVACCAL antes de generar.")
(princ)
