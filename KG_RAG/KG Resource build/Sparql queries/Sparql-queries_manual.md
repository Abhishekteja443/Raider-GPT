## CQ1: Which colleges, schools, and campuses belong to the university, and which departments sit under each college or school?

SELECT ?parentLabel ?childLabel WHERE {
  wsu:WrightStateUniversity wsu:hasPart ?parent .
  ?parent wsu:hasPart ?child .
  ?parent rdfs:label ?parentLabel . ?child rdfs:label ?childLabel .
} ORDER BY ?parentLabel ?childLabel


## CQ2: Which degree programs does a given department offer (here: Computer Science and Engineering)?

SELECT ?programLabel ?type WHERE {
  wsu:ComputerScienceAndEngineering wsu:offersCredential ?p .
  ?p rdfs:label ?programLabel ; rdf:type ?t .
  ?t rdfs:label ?type .
  FILTER (?t != wsu:Credential)
} ORDER BY ?programLabel


## CQ3: What are the location, phone, and email of each engineering department?

SELECT ?deptLabel ?location ?phone ?email WHERE {
  wsu:CollegeOfEngineeringAndComputerScience wsu:hasPart ?d .
  ?d a wsu:Department ; rdfs:label ?deptLabel ;
     wsu:locatedIn/rdfs:label ?location ;
     wsu:hasContact ?c .
  ?c wsu:hasPhone ?phone .
  OPTIONAL { ?c wsu:hasEmail ?email }
} ORDER BY ?deptLabel

