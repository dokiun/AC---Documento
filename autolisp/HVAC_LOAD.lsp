;;; APPLOAD this file. Each module is plain AutoLISP.
(setq hv:loader-path (findfile "HVAC_LOAD.lsp"))
(setq hv:base (if hv:loader-path
                (vl-filename-directory hv:loader-path)
                (vl-filename-directory
                  (vl-string-right-trim "\\/" (getvar "DWGPREFIX")))))
(foreach f '("HVAC_CORE.lsp" "HVAC_DATA.lsp" "HVACDUCT.lsp" "HVACPIPE.lsp"
             "HVACEQUIP.lsp" "HVACACCESS.lsp" "HVACDIFF.lsp" "HVACANNO.lsp"
             "HVACPLANS.lsp" "HVACROOF.lsp" "HVACSHEETS.lsp" "HVACMEP.lsp" "HVACQA.lsp"
             "HVACSTYLE.lsp" "HVAC_RUN.lsp")
  (load (strcat hv:base "\\" f)))
(prompt "\nHVAC_LOAD listo: HVACCAL, HVACALL y comandos por disciplina.") (princ)
