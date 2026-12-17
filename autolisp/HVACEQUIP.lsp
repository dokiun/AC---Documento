;;; Equipment envelopes. Dimensions are layout reservations, not manufacturer-certified footprints.
(defun hv:equip (key level center w h label / p s)
  (setq p (hv:xy level center)
        s (distance (hv:xy level '(0 0)) (hv:xy level '(1 0))))
  (hv:rect (strcat "EQUIP|" key) "HVAC_EQUIP" p (* w s) (* h s) 0.0)
  (hv:text (strcat "EQUIPLABEL|" key) (hv:point p 0.0) label 0.30))

(defun c:HVACEQUIP ()
  (if (hv:ready)
    (progn
      ;; Roof equipment is coordinated on HVAC_CUBIERTA, not overlaid on P2 rooms.
      (hv:equip "EX-S1" "P1" '(10.84 5.0) 1.0 1.0 "EX-S1  315 L/s")
      (hv:equip "EX-S2" "P1" '(64.84 5.0) 1.0 1.0 "EX-S2  315 L/s")
      (prompt "\nHVACEQUIP: equipos de cubierta en HVACROOF; extractores P1 identificados."))
    (prompt "\nHVACEQUIP: ejecute HVACCAL primero."))
  (princ))
(prompt "\nHVACEQUIP cargado.") (princ)
