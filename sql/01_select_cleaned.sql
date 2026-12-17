

SELECT 

passengerid, 

case when trim(upper(homeplanet)) = 'EARTH' then 1 
	when homeplanet is null then 0
	else 0 end as homeplanet_earth,
case when trim(upper(homeplanet)) = 'EUROPA' then 1 
	when homeplanet is null then 0
	else 0 end as homeplanet_europa,
case when trim(upper(homeplanet)) = 'MARS' then 1 
	when homeplanet is null then 0
	else 0 end as homeplanet_mars,
case when homeplanet = '' then 1
	else 0 end as homeplanet_null,	
	
case when cyrosleep is null then -1 
	when cyrosleep then 1 
	else 0 end as cyrosleep,

case when split_part(cabin, '/',1) = '' then -999
	 else ASCII(UPPER(split_part(cabin, '/',1))) - ASCII('A') end as cabin_deck,
 case when split_part(cabin, '/',2) = '' then -999
	 else split_part(cabin, '/',2)::INT end as cabin_num,
 case when split_part(cabin, '/',3) = '' then 0
 	when split_part(cabin, '/',3) = 'P' then 1
	else 0 end as cabin_side_p,
 case when split_part(cabin, '/',3) = '' then 0
 	when split_part(cabin, '/',3) = 'S' then 1
	else 0 end as cabin_side_s,
 case when split_part(cabin, '/',3) = '' then 1
	else 0 end as cabin_side_null,
	
case when trim(upper(destination)) = '55 CANCRI E' then 1 
	when destination is null then 0
	else 0 end as destination_cancrie,
case when trim(upper(destination)) = 'PSO J318.5-22' then 1 
	when destination is null then 0
	else 0 end as destination_pso,
case when trim(upper(destination)) = 'TRAPPIST-1E' then 1 
	when destination is null then 0
	else 0 end as destination_trappist,
case when  destination = '' then 1
	else 0 end as destination_null	,
	
case when age is null then -999
	else age::INT end as age,

case when vip is null then -1 
	when vip then 1 
	else 0 end as vip,
	
case when roomservice is null then -999
	else roomservice end as roomservice,
case when foodcourt is null then -999
	else foodcourt end as foodcourt,
case when shoppingmall is null then -999
	else shoppingmall end as shoppingmall,
case when spa is null then -999
	else spa end as spa,
case when "VRDeck" is null then -999
	else "VRDeck" end as vrdeck,
				
case when (roomservice is null 
		or foodcourt is null
		or shoppingmall is null
		or spa is null
		or "VRDeck" is null) then 0
	else 1 end as spent_no_null	,
	
case when name  = '' then 'NONAME'	
	else trim(upper(split_part(name, ' ',1))) end as first_name,
case when name  = '' then 'NONAME'	
	else trim(upper(split_part(name, ' ',2))) end as last_name	,
	
case when (	passengerid = '' or passengerid is null
		or homeplanet = '' or homeplanet is null
		or cyrosleep is null
		or cabin = '' or cabin is null
		or destination = '' or destination is null		
		or age is null				
		or roomservice is null 
		or foodcourt is null
		or shoppingmall is null
		or spa is null
		or "VRDeck" is null
		or name = '' or name is null					
		) then 0
	else 1 end as no_null,

case when (	passengerid = '' or passengerid is null
		or homeplanet = '' or homeplanet is null
		or cyrosleep is null
		or cabin = '' or cabin is null
		or destination = '' or destination is null		
		or age is null									
		) then 0
	else 1 end as no_null_not_spent_name,
		
case when transported is null then -1 
	when transported then 1 
	else 0 end as transported
	
FROM spaceship.train_raw




































create table spaceship.test_clean
as
(


SELECT 

"PassengerId" as passengerid, 

case when trim(upper("HomePlanet")) = 'EARTH' then 1 
	when "HomePlanet" is null then 0
	else 0 end as homeplanet_earth,
case when trim(upper("HomePlanet")) = 'EUROPA' then 1 
	when "HomePlanet" is null then 0
	else 0 end as homeplanet_europa,
case when trim(upper("HomePlanet")) = 'MARS' then 1 
	when "HomePlanet" is null then 0
	else 0 end as homeplanet_mars,
case when "HomePlanet" = '' then 1
	else 0 end as homeplanet_null,	
	
case when "CryoSleep" is null then -1 
	when "CryoSleep" then 1 
	else 0 end as cyrosleep,

case when split_part("Cabin", '/',1) = '' then -999
	 else ASCII(UPPER(split_part("Cabin", '/',1))) - ASCII('A') end as cabin_deck,
 case when split_part("Cabin", '/',2) = '' then -999
	 else split_part("Cabin", '/',2)::INT end as cabin_num,
 case when split_part("Cabin", '/',3) = '' then 0
 	when split_part("Cabin", '/',3) = 'P' then 1
	else 0 end as cabin_side_p,
 case when split_part("Cabin", '/',3) = '' then 0
 	when split_part("Cabin", '/',3) = 'S' then 1
	else 0 end as cabin_side_s,
 case when split_part("Cabin", '/',3) = '' then 1
	else 0 end as cabin_side_null,
	
case when trim(upper("Destination")) = '55 CANCRI E' then 1 
	when "Destination" is null then 0
	else 0 end as destination_cancrie,
case when trim(upper("Destination")) = 'PSO J318.5-22' then 1 
	when "Destination" is null then 0
	else 0 end as destination_pso,
case when trim(upper("Destination")) = 'TRAPPIST-1E' then 1 
	when "Destination" is null then 0
	else 0 end as destination_trappist,
case when  "Destination" = '' then 1
	else 0 end as destination_null	,
	
case when "Age" is null then -999
	else "Age"::INT end as age,

case when "VIP" is null then -1 
	when "VIP" then 1 
	else 0 end as vip,
	
case when "RoomService" is null then -999
	else "RoomService" end as roomservice,
case when "FoodCourt" is null then -999
	else "FoodCourt" end as foodcourt,
case when "ShoppingMall" is null then -999
	else "ShoppingMall" end as shoppingmall,
case when "Spa" is null then -999
	else "Spa" end as spa,
case when "VRDeck" is null then -999
	else "VRDeck" end as vrdeck,
				
case when ("RoomService" is null 
		or "FoodCourt" is null
		or "ShoppingMall" is null
		or "Spa" is null
		or "VRDeck" is null) then 0
	else 1 end as spent_no_null	,
	
case when "Name"  = '' then 'NONAME'	
	else trim(upper(split_part("Name", ' ',1))) end as first_name,
case when "Name"  = '' then 'NONAME'	
	else trim(upper(split_part("Name", ' ',2))) end as last_name	,
	
case when (	"PassengerId" = '' or "PassengerId" is null
		or "HomePlanet" = '' or "HomePlanet" is null
		or "CryoSleep" is null
		or "Cabin" = '' or "Cabin" is null
		or "Destination" = '' or "Destination" is null		
		or "Age" is null				
		or "RoomService" is null 
		or "FoodCourt" is null
		or "ShoppingMall" is null
		or "Spa" is null
		or "VRDeck" is null
		or "Name"  = '' or "Name"  is null					
		) then 0
	else 1 end as no_null,

case when (	"PassengerId" = '' or "PassengerId" is null
		or "HomePlanet" = '' or "HomePlanet" is null
		or "CryoSleep" is null
		or "Cabin" = '' or "Cabin" is null
		or "Destination" = '' or "Destination" is null		
		or "Age" is null									
		) then 0
	else 1 end as no_null_not_spent_name
	
FROM spaceship.test_raw

)