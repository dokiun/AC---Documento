;;; Conceptual chilled-water loop, plan P2. Sizes and flows from the BOD.
(defun hv:pipe-path (key layer points dn flow / mapped)
  (setq mapped (hv:map-points "P2" points))
  (hv:poly (strcat "PIPE|" key) layer mapped nil)
  (hv:text (strcat "PIPELABEL|" key) (car mapped)
           (strcat key " DN" (itoa dn) "  " (rtos flow 2 2) " L/s") 0.23))

(defun c:HVACPIPE ()
  (if (hv:ready)
    (progn
      ;; Chiller/pump on north service platform, two separate chilled-water pipes.
      (hv:pipe-path "AF-COMUN" "HVAC_AFL" '((45 -5.2) (39 -5.2) (39 -4.7)) 100 14.15)
      (hv:pipe-path "AR-COMUN" "HVAC_AFR" '((45 -5.8) (39.6 -5.8) (39.6 -5.3)) 100 14.15)
      (hv:pipe-path "AF-UTA01" "HVAC_AFL" '((39 -4.7) (27 -4.7)) 100 10.99)
      (hv:pipe-path "AR-UTA01" "HVAC_AFR" '((39.6 -5.3) (27 -5.3)) 100 10.99)
      (hv:pipe-path "AF-UTA02" "HVAC_AFL" '((39 -4.7) (36 -4.7)) 50 3.16)
      (hv:pipe-path "AR-UTA02" "HVAC_AFR" '((39.6 -5.3) (36 -5.3)) 50 3.16)
      (prompt "\nHVACPIPE: AF/AR 7/12 C, DN100 comun, DN100 UTA-01, DN50 UTA-02."))
    (prompt "\nHVACPIPE: ejecute HVACCAL primero."))
  (princ))
(prompt "\nHVACPIPE cargado.") (princ)
