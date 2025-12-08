-- Ticket: USR-1234
-- Author: Scott 
-- Date: 2025-02-03
-- Database: abc_products
-- Test Query: SELECT IF(COUNT(ROUTINE_NAME)=0,0,1) FROM information_schema.ROUTINES WHERE ROUTINE_SCHEMA LIKE "abc_products" AND ROUTINE_NAME="upd_user_info" AND ROUTINE_DEFINITION LIKE "%updatedByName%";
-- Test Result: 0
-- Dependencies:
-- Notes: insert new User records from Excel - update if employee_id already exists 

USE abc_products;


DROP PROCEDURE IF EXISTS upd_user_info;

DELIMITER //


CREATE DEFINER=`root`@`localhost` PROCEDURE `upd_user_info`(
	IN `in_user_id` VARCHAR(80)
)
LANGUAGE SQL
NOT DETERMINISTIC
CONTAINS SQL
SQL SECURITY DEFINER
COMMENT 'insert new User records from Excel - update if employee_id already exists'
BEGIN

	-- CALL upd_user_info('scott');
	-- select * from Employee;
	-- select * from Employee_stage;
	-- select * from Employee e inner join Division d on d.division_id = e.division_id ;
	-- select count(*) from Employee;
	-- select * from Division;
	
	-- truncate table Employee;
	-- truncate table Division;
	
	insert into Division ( name, parent_division_id, created_by)
	select distinct division_name, 0, in_user_id from Employee_stage e
	where not exists (select d2.division_id from Division d2 where d2.name = e.division_name);
	
	-- Update the Employee table for records that already exists
	update Employee e inner join Employee_stage es on e.employee_id = es.employee_id
	set e.first_name = es.first_name, e.date_updated = now(), e.updated_by = in_user_id where e.first_name <> es.first_name;
	
	update Employee e inner join Employee_stage es on e.employee_id = es.employee_id
	set e.last_name = es.last_name, e.date_updated = now(), e.updated_by = in_user_id where e.last_name <> es.last_name;
	update Employee e inner join Employee_stage es on e.employee_id = es.employee_id
	set e.telephone = es.telephone, e.date_updated = now(), e.updated_by = in_user_id where e.telephone <> es.telephone;
	update Employee e inner join Employee_stage es on e.employee_id = es.employee_id
	set e.email_id = es.email_id, e.date_updated = now(), e.updated_by = in_user_id where e.email_id <> es.email_id;
	update Employee e inner join Employee_stage es on e.employee_id = es.employee_id
	set e.gender = es.gender, e.date_updated = now(), e.updated_by = in_user_id where e.gender <> es.gender;
	update Employee e inner join Employee_stage es on e.employee_id = es.employee_id
	set e.hire_date = es.hire_date, e.date_updated = now(), e.updated_by = in_user_id where e.hire_date <> es.hire_date;
	
	
	update Employee e inner join Employee_stage es on e.employee_id = es.employee_id inner join Division d on es.division_name = d.name
	set e.division_id = d.division_id, e.date_updated = now(), e.updated_by = in_user_id where e.division_id <> d.division_id;
	
	
	insert into Employee (employee_id,first_name,last_name,telephone,email_id,gender,hire_date,division_id,created_by)
	select es.employee_id,es.first_name,es.last_name,es.telephone,es.email_id,es.gender,es.hire_date, IFNULL(d.division_id,0), in_user_id
	from Employee_stage es left join Division d on d.name = es.division_name 
	where not exists (select e2.employee_id from Employee e2 where e2.employee_id = es.employee_id);
	
END


//

DELIMITER ;