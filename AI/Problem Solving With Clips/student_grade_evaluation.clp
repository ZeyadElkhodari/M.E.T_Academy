; Student Grade Evaluation System
; A simple CLIPS project that evaluates a student's grade.

(deftemplate student
   (slot grade)
)

(defrule excellent
   (student (grade ?g&:(>= ?g 90)))
   =>
   (printout t "Grade: Excellent" crlf)
)

(defrule very-good
   (student (grade ?g&:(and (>= ?g 75) (< ?g 90))))
   =>
   (printout t "Grade: Very Good" crlf)
)

(defrule pass
   (student (grade ?g&:(and (>= ?g 50) (< ?g 75))))
   =>
   (printout t "Grade: Pass" crlf)
)

(defrule fail
   (student (grade ?g&:(< ?g 50)))
   =>
   (printout t "Grade: Fail" crlf)
)

; Get the grade from the user, then run the matching rule.
(printout t "Enter student grade (0-100): ")
(bind ?grade (read))

(if (and (numberp ?grade) (>= ?grade 0) (<= ?grade 100))
   then
      (assert (student (grade ?grade)))
      (run)
   else
      (printout t "Please enter a number from 0 to 100." crlf)
)
