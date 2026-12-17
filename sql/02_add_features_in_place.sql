alter table spaceship."train_cleaned"
 add cabin_deck varchar(50);
alter table spaceship."train_cleaned"
 add cabin_num varchar(50);
alter table spaceship."train_cleaned"
 add cabin_side varchar(50);

alter table spaceship."train_cleaned"
 add spent_amount int;

alter table spaceship."train_cleaned" 
 add first_name varchar(50);
alter table spaceship."train_cleaned"
 add last_name varchar(50);

alter table spaceship."train_cleaned"
 add NO_NULL varchar(50);

alter table spaceship."train_cleaned"
 add NO_NULL_SPENT varchar(50);













update spaceship."train_cleaned"
set cabin_deck = split_part(cabin, '/',1)
,cabin_num =  split_part(cabin, '/',2)
,cabin_side = split_part(cabin, '/',3)



update spaceship."train_cleaned"
set first_name = split_part(name, ' ',1)
, last_name = split_part(name, ' ',2)



update spaceship."train_cleaned"
set spent_amount = coalesce(roomservice,0) + coalesce(foodcourt,0) + coalesce(shoppingmall,0) + coalesce(spa,0) + coalesce(vrdeck,0)


update spaceship."train_cleaned"
set no_null = 'NULL FOUND'



update spaceship."train_cleaned"
set no_null = 'NO NULL'
where passengerid is not null
and homeplanet is not null
and cyrosleep is not null
and cabin is not null
and  destination is not null
and  age is not null
and  vip is not null
and  roomservice is not null
and  foodcourt is not null
and  shoppingmall is not null
and  spa is not null
and  vrdeck is not null
and  name is not null











update spaceship."train_cleaned"
set NO_NULL_SPENT = 'NULL FOUND'



update spaceship."train_cleaned"
set NO_NULL_SPENT = 'NO NULL'
where
  roomservice is not null
and  foodcourt is not null
and  shoppingmall is not null
and  spa is not null
and  vrdeck is not null




















alter table spaceship."train_cleaned"
 add age_group_5 varchar(50);



update spaceship."train_cleaned"
set age_group_5 = concat(age/5 * 5, '-' , age/5*5+4) 




select age_group_5, count(1) as total_count,
sum(case when transported = true then 1 else 0 end) as total_transported,
sum(case when transported = true then 1 else 0 end):: double precision /count(1) as perc_transported
from spaceship."train_cleaned"
group by age_group_5
order by age_group_5 asc















alter table spaceship."train_cleaned"
 add cyrosleep_int int;


alter table spaceship."train_cleaned"
 add vip_int int;



alter table spaceship."train_cleaned"
 add transported_int int;




update spaceship."train_cleaned"
set cyrosleep_int =  case when cyrosleep then 1 else 0 end  ,  
vip_int  =  case when vip then 1 else 0 end ,
transported_int  =  case when transported then 1 else 0 end













--analysis
--6o% - is defined as not strong for initial overview



--one to one analysis for transported

--home planet
-- EUROPA has 65%+ transported rate, null value and other not hold much 
-- earth has low,  42% not transported but not strong enough

select homeplanet, count(1) as total_count,
sum(transported_int) as total_transported,
sum(transported_int):: double precision /count(1) as perc_transported
from spaceship."train_cleaned"
group by homeplanet
order by homeplanet asc



--cyrosleep
--strong relation
--false cyrosleep 33% transported
--true 81.7% transported
--relation to cabin?
select cyrosleep, count(1) as total_count,
sum(transported_int) as total_transported,
sum(transported_int):: double precision /count(1) as perc_transported
from spaceship."train_cleaned"
group by cyrosleep
order by cyrosleep asc



--destination
--not so strong result
--55 Cancri  have higher? 60% but not strong overall

select destination, count(1) as total_count,
sum(transported_int) as total_transported,
sum(transported_int):: double precision /count(1) as perc_transported
from spaceship."train_cleaned"
group by destination
order by destination asc



--age/age group broken down by 5
--overall not too strong, age 0-4 has signification higher, age 60+ seems lower but could be due to low sample
select age_group_5, count(1) as total_count,
sum(case when transported = true then 1 else 0 end) as total_transported,
sum(case when transported = true then 1 else 0 end):: double precision /count(1) as perc_transported
from spaceship."train_cleaned"
group by age_group_5
order by age_group_5 asc






--vip 
--vip tend to be transported more
select vip, count(1) as total_count,
sum(transported_int) as total_transported,
sum(transported_int):: double precision /count(1) as perc_transported
from spaceship."train_cleaned"
group by vip
order by vip asc



--cabin, broken down into deck, num side
--


select cabin_deck, count(1) as total_count,
sum(transported_int) as total_transported,
sum(transported_int):: double precision /count(1) as perc_transported
from spaceship."train_cleaned"
group by cabin_deck
order by cabin_deck asc
;



select cabin_num, count(1) as total_count,
sum(transported_int) as total_transported,
sum(transported_int):: double precision /count(1) as perc_transported
from spaceship."train_cleaned"
group by cabin_num
order by cabin_num asc
;



select cabin_side, count(1) as total_count,
sum(transported_int) as total_transported,
sum(transported_int):: double precision /count(1) as perc_transported
from spaceship."train_cleaned"
group by cabin_side
order by cabin_side asc
;



select cabin_deck||cabin_side, count(1) as total_count,
sum(transported_int) as total_transported,
sum(transported_int):: double precision /count(1) as perc_transported
from spaceship."train_cleaned"
group by cabin_deck ||cabin_side
order by cabin_deck||cabin_side asc
;






--spent amount
--no spent = higher transported?
select spent_amount, count(1) as total_count,
sum(transported_int) as total_transported,
sum(transported_int):: double precision /count(1) as perc_transported
from spaceship."train_cleaned"
group by spent_amount
having count(1) > 500
order by sum(transported_int):: double precision /count(1) desc

;







--name
--seems some significant value

select last_name, count(1) as total_count,
sum(transported_int) as total_transported,
sum(transported_int):: double precision /count(1) as perc_transported
from spaceship."train_cleaned"
group by last_name
order by last_name asc
;



--no null
--no impact

select no_null, count(1) as total_count,
sum(transported_int) as total_transported,
sum(transported_int):: double precision /count(1) as perc_transported
from spaceship."train_cleaned"
group by no_null
order by no_null asc
;


