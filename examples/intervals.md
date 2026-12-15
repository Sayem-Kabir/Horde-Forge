# Practice job — elapsed minutes

Create a Python 3.12 module elapsed.py with a function minutes(start, end).
Both inputs must be strings of exactly five ASCII characters in 24-hour HH:MM
format, from 00:00 through 23:59. Raise ValueError for any invalid input.
Return the integer minutes from start to the next occurrence of end, crossing
midnight when needed. Equal times return 0. For example, 23:55 to 00:05
returns 10. Use the standard library only. Include development tests.
Have the independent reviewer check the frozen result against this contract
and return any reproduced defect for repair before reporting the outcome.
