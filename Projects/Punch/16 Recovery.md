---
tags:
  - punch
  - security
---
Run this query to recover somebody's pin:

select e.first_name, e.last_name, p.pin, p.updated_at
from employees e
left join employee_pins p on p.employee_id = e.id
order by e.first_name;

delete test profile
delete from employees where first_name = 'Test' and last_name = 'Test';

