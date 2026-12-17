;;; Draw model-space plan frames; the architectural drawing remains intact.
(defun hv:frame (level key a b title / x1 y1 x2 y2 p1 p2 p3 p4)
  (setq p1 (hv:point (hv:xy level a) 0.0)
        p2 (hv:point (hv:xy level (list (car b) (cadr a))) 0.0)
        p3 (hv:point (hv:xy level b) 0.0)
        p4 (hv:point (hv:xy level (list (car a) (cadr b))) 0.0))
  (hv:poly (strcat "FRAME|" key) "HVAC_TEXT" (list p1 p2 p3 p4) T)
  (hv:text (strcat "FRAME|" key "|TITLE") p1 title 0.5))

(defun c:HVACPLANS ()
  (if (hv:ready)
    (progn
      (hv:frame "P2" "P2" '(-5 -10) '(80 40) "PLANO HVAC P2  |  REDES DE AIRE")
      (hv:frame "P1" "P1" '(2 -10) '(73 33) "PLANO HVAC P1  |  SALAS Y SANITARIOS")
      (prompt "\nHVACPLANS: marcos de P1 y P2 creados en modelo. Prepare layouts/escala para impresion."))
    (prompt "\nHVACPLANS: ejecute HVACCAL primero."))
  (princ))
(prompt "\nHVACPLANS cargado.") (princ)
