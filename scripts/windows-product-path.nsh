; Keep the default install location separate from the other edition.
; PRODUCT_FILENAME still names the application, executable and uninstaller.
!ifdef APP_FILENAME
  !undef APP_FILENAME
!endif
!define APP_FILENAME "SecondMindPi"
