(defun c:HVACALL ()
  (if (hv:ready)
    (progn
      (c:HVACDUCT) (c:HVACEQUIP)
      (c:HVACDIFF) (c:HVACANNO) (c:HVACROOF) (c:HVACSTYLE)
      (prompt "\nHVACALL terminado. Revise interferencias y guarde la copia del DWG."))
    (prompt "\nHVACALL: ejecute HVACCAL primero en el DWG de trabajo."))
  (princ))
(prompt "\nHVACALL listo.") (princ)
