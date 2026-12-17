;;; Presentation pass for the generated 2D HVAC plan.
;;; Keeps all calculated labels on HVAC_DETAIL and adds translucent color fills.
(defun hv:xkey (e / x)
  (setq x (assoc -3 (entget e '("HVACGEN"))))
  (if x (cdr (cadr (cadr x))) ""))

(defun hv:prefix (s p)
  (= (substr s 1 (strlen p)) p))

(defun hv:verts (e / data result)
  (setq data (entget e) result nil)
  (foreach pair data
    (if (= (car pair) 10) (setq result (cons (cdr pair) result))))
  (reverse result))

(defun hv:fill-layer (layer)
  (cond ((= layer "HVAC_S1") "HVAC_FILL_S1")
        ((= layer "HVAC_R1") "HVAC_FILL_R1")
        ((= layer "HVAC_S2") "HVAC_FILL_S2")
        ((= layer "HVAC_R2") "HVAC_FILL_R2")
        ((= layer "HVAC_EX") "HVAC_FILL_EX")
        (T nil)))

(defun hv:fill-rgb (layer)
  (cond ((= layer "HVAC_FILL_S1") 175846)   ; 2,173,230
        ((= layer "HVAC_FILL_R1") 13903766) ; 212,36,118
        ((= layer "HVAC_FILL_S2") 2330170)  ; 35,142,58
        ((= layer "HVAC_FILL_R2") 10186939) ; 155,110,187
        ((= layer "HVAC_FILL_EX") 15156255) ; 231,73,31
        (T 12632256)))

(defun hv:fill-one (e / key layer dst pts p1 p2 p3 p4)
  (setq key (hv:xkey e) layer (cdr (assoc 8 (entget e)))
        dst (hv:fill-layer layer))
  (if (and dst (hv:prefix key "DUCT|")
           (not (hv:has (strcat "FILL|" key)))
           (= (length (setq pts (hv:verts e))) 4))
    (progn
      (setq p1 (hv:point (nth 0 pts) 0.0)
            p2 (hv:point (nth 1 pts) 0.0)
            p3 (hv:point (nth 2 pts) 0.0)
            p4 (hv:point (nth 3 pts) 0.0))
      (entmakex (list '(0 . "SOLID") (cons 8 dst)
                     (cons 10 p1) (cons 11 p2)
                     (cons 12 p4) (cons 13 p3)
                     (cons 420 (hv:fill-rgb dst))
                     '(440 . 33554559)
                     (hv:tag (strcat "FILL|" key)))))))

(defun hv:detail-layer (off / e data c)
  (hv:layer "HVAC_DETAIL" 8 "Continuous")
  (setq e (tblobjname "LAYER" "HVAC_DETAIL") data (entget e)
        c (cdr (assoc 62 data)))
  (if (and off (> c 0)) (entmod (subst (cons 62 (- c)) (assoc 62 data) data)))
  (if (and (not off) (< c 0)) (entmod (subst (cons 62 (- c)) (assoc 62 data) data))))

(defun hv:move-detail (/ ss i e key data)
  (setq ss (ssget "_X" '((8 . "HVAC_TEXT") (410 . "Model"))) i 0)
  (if ss (while (< i (sslength ss))
    (setq e (ssname ss i) key (hv:xkey e))
    (if (or (hv:prefix key "DUCTNOTE|") (hv:prefix key "TERMINALNO|"))
      (progn (setq data (entget e))
             (entmod (subst '(8 . "HVAC_DETAIL") (assoc 8 data) data))))
    (setq i (1+ i)))))

(defun hv:tag-main (/ r red id q w h pts level p)
  (foreach r hv:data-ducts
    (setq red (nth 0 r) id (nth 1 r) q (nth 2 r)
          w (nth 3 r) h (nth 4 r)
          pts (hv:runpoints red id (nth 7 r))
          level (hv:network-level red id))
    (if (and (> q 1400.0) pts (not (wcmatch id "P1-*,P2-*")))
      (progn
        (setq p (hv:xy level (car pts)))
        (hv:text (strcat "MAINTAG|" red "|" id)
                 (hv:point (list (+ (car p) 0.2) (+ (cadr p) 0.28)) 0.0)
                 (strcat red " " id "  " (itoa (fix w)) "x" (itoa (fix h))
                         "  " (rtos q 2 0) " L/s") 0.27)))))

(defun hv:terminal-blades (/ ss i e key pts x1 y1 x2 y2 cx cy layer)
  (setq ss (ssget "_X" '((0 . "LWPOLYLINE") (410 . "Model"))) i 0)
  (if ss (while (< i (sslength ss))
    (setq e (ssname ss i) key (hv:xkey e))
    (if (and (hv:prefix key "TERMINAL|") (= (length (setq pts (hv:verts e))) 4))
      (progn
        (setq x1 (apply 'min (mapcar 'car pts)) x2 (apply 'max (mapcar 'car pts))
              y1 (apply 'min (mapcar 'cadr pts)) y2 (apply 'max (mapcar 'cadr pts))
              cx (/ (+ x1 x2) 2.0) cy (/ (+ y1 y2) 2.0)
              layer (cdr (assoc 8 (entget e))))
        (hv:line (strcat "BLADE|" key "|1") layer
                 (list (+ x1 (* 0.2 (- x2 x1))) (+ y1 (* 0.33 (- y2 y1))) 0.0)
                 (list (- x2 (* 0.2 (- x2 x1))) (+ y1 (* 0.33 (- y2 y1))) 0.0))
        (hv:line (strcat "BLADE|" key "|2") layer
                 (list (+ x1 (* 0.2 (- x2 x1))) (+ y1 (* 0.67 (- y2 y1))) 0.0)
                 (list (- x2 (* 0.2 (- x2 x1))) (+ y1 (* 0.67 (- y2 y1))) 0.0))))
    (setq i (1+ i)))))

(defun c:HVACDETAILON () (hv:detail-layer nil) (princ))
(defun c:HVACDETAILOFF () (hv:detail-layer T) (princ))

(defun c:HVACSTYLE (/ ss i)
  (if (hv:ready)
    (progn
      (hv:layer "HVAC_FILL_S1" 4 "Continuous")
      (hv:layer "HVAC_FILL_R1" 200 "Continuous")
      (hv:layer "HVAC_FILL_S2" 3 "Continuous")
      (hv:layer "HVAC_FILL_R2" 201 "Continuous")
      (hv:layer "HVAC_FILL_EX" 30 "Continuous")
      (hv:layer "HVAC_DETAIL" 8 "Continuous")
      (setq ss (ssget "_X" '((0 . "LWPOLYLINE") (410 . "Model"))) i 0)
      (if ss (while (< i (sslength ss))
        (hv:fill-one (ssname ss i))
        (setq i (1+ i))))
      (hv:move-detail)
      (hv:terminal-blades)
      (hv:detail-layer T)
      (prompt "\nHVACSTYLE: relleno translucido, etiquetas principales y simbolos de terminales listos."))
    (prompt "\nHVACSTYLE: ejecute HVACALL sobre una copia del DWG primero."))
  (princ))
(prompt "\nHVACSTYLE cargado.") (princ)
