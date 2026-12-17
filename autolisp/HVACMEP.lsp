;;; Native MEP bridge. Catalog/routing choices depend on the installed MEP profile.
;;; This command presents a selected calculated run and starts MEP's DUCTADD.
(defun hv:find-duct (id / r result)
  (setq result nil)
  (foreach r hv:data-ducts (if (= (strcase (cadr r)) (strcase id)) (setq result r)))
  result)

(defun c:HVACMEPDUCT (/ id r red lev pts)
  (if (hv:ready)
    (progn
      (setq id (getstring T "\nID del tramo calculado (ej. S1-00): ")
            r (hv:find-duct id))
      (if r
        (progn
          (setq red (car r) lev (hv:network-level red id)
                pts (hv:map-points lev (hv:runpoints red id (nth 7 r))))
          (prompt (strcat "\n" red "/" id "  " (itoa (fix (nth 3 r))) "x"
                          (itoa (fix (nth 4 r))) " mm, " (rtos (nth 2 r) 2 0) " L/s."))
          (prompt "\nConfigure en Properties el sistema, preferencia de trazado y tamano indicado; marque el trazado sobre la guia.")
          (if (getcname "DUCTADD")
            (command "_.DUCTADD")
            (prompt "\nDUCTADD no esta registrado. Abra AutoCAD MEP con su perfil y catalogo HVAC.")))
        (prompt "\nTramo no encontrado."))))
  (princ))

(defun c:HVACMEPPIPE ()
  (if (hv:require-copy)
    (progn
      (prompt "\nSeleccione en Properties: sistema agua helada 7/12 C, routing y DN100/DN50 segun HVACPIPE.")
      (if (getcname "PIPEADD") (command "_.PIPEADD")
        (prompt "\nPIPEADD no esta registrado. Use el perfil MEP y catalogo de tuberias."))))
  (princ))

(prompt "\nHVACMEP: puentes guiados DUCTADD/PIPEADD cargados.") (princ)
