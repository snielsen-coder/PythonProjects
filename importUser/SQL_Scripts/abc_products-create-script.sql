-- create database abc_products;

use abc_products;

-- create test userid and grant access 
/*
CREATE USER 'goofball'@'localhost' identified By 'Test!234';
select user, host from mysql.user;
show grants for 'goofball'@'localhost';
grant all privileges on *.* to 'goofball'@'localhost';
flush privileges;
-- drop user 'goofball'@'%';
*/

drop table if exists Employee;

CREATE TABLE Employee (
    employee_id INT PRIMARY KEY AUTO_INCREMENT,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL, 
    telephone VARCHAR(50) NOT NULL DEFAULT '',
    email_id VARCHAR(100) UNIQUE,
    title VARCHAR(100) NOT NULL DEFAULT '',
    gender VARCHAR(20) NOT NULL DEFAULT '',
    hire_date DATE DEFAULT NOW(),
    division_id int default 0,
    date_created DATETIME DEFAULT NOW(),
    date_updated DATETIME DEFAULT NOW(),
    created_by VARCHAR(50) NOT NULL DEFAULT '',
    updated_by VARCHAR(50) NOT NULL DEFAULT ''
 );
-- alter table Employee drop column `gender`;


-- alter table Employee add column `title` VARCHAR(100) NOT NULL DEFAULT '' after `email_id`;
-- alter table Employee add column `gender` VARCHAR(20) NOT NULL DEFAULT '' after `title`;
-- alter table Employee modify column `gender` VARCHAR(20) NOT NULL DEFAULT '';

drop table if exists Employee_stage;

CREATE TABLE Employee_stage (
    employee_id INT PRIMARY KEY AUTO_INCREMENT,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL, 
    telephone VARCHAR(50) NOT NULL DEFAULT '',
    email_id VARCHAR(100) UNIQUE,
    title VARCHAR(100) NOT NULL DEFAULT '',
    gender VARCHAR(20) NOT NULL DEFAULT '',
    hire_date DATE DEFAULT NOW(),
    division_name VARCHAR(100) NOT NULL DEFAULT '', -- this needs to be translated to the divion_id on insert
    date_created DATETIME DEFAULT NOW(),
    date_updated DATETIME DEFAULT NOW(),
    created_by VARCHAR(50) NOT NULL DEFAULT '',
    updated_by VARCHAR(50) NOT NULL DEFAULT ''
 );

alter table Employee_stage modify column `gender` VARCHAR(20) NOT NULL DEFAULT '';


select * from Employee_stage;

-- employee_id,first_name,last_name,telephone,email_id,title,gender,hire_date,division_id,date_created,date_updated,created_by,updated_by
drop table Division;

CREATE TABLE Division (
    division_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(500) NOT NULL,
    parent_division_id int default 0,
    date_created DATETIME DEFAULT NOW(),
    date_updated DATETIME DEFAULT NOW(),
    created_by VARCHAR(50) NOT NULL DEFAULT '',
    updated_by VARCHAR(50) NOT NULL DEFAULT ''
 );

/*
insert into Division (name,parent_division_id,created_by) values ('Sales',0, 'daman');

insert into employee (first_name,last_name,telephone,email_id,hire_date,division_id,created_by) values ('bob','test','888-333-4444','test@test.com',date(now()),1,'daman');
insert into employee (first_name,last_name,telephone,email_id,hire_date,division_id,created_by) values ('jon','test','888-333-5555','jon@test.com',date(now()),1,'daman');
insert into employee (first_name,last_name,telephone,email_id,hire_date,division_id,created_by) values ('ed','test','888-333-6666','ed@test.com',date(now()),1,'daman');
*/
select * from employee;
select * from Division;

