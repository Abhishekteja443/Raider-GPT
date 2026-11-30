## Classes (45)

### Organizational structure (9)
1. `University`
2. `AcademicUnit` *(abstract superclass of College/School/Department)*
3. `College`
4. `School`
5. `Department`
6. `BranchCampus`
7. `Office`
8. `Center`
9. `Organization` *(abstract superclass of StudentOrganization/Committee)*

### Sub-organizations (2)
10. `StudentOrganization`
11. `Committee`

### Credentials (4)
12. `Credential` *(abstract superclass)*
13. `DegreeProgram`
14. `Certificate`
15. `Minor`

### People & governance (3)
16. `Person`
17. `LeadershipRole`
18. `ProvostDivision`

### Contact & place (3)
19. `ContactPoint`
20. `Location`
21. `SocialMediaChannel`

### Policy (3)
22. `Policy`
23. `PolicySeries`
24. `PolicyCategory`

### Recognition & communications (5)
25. `Accreditation`
26. `Recognition`
27. `Announcement`
28. `NewsArticle`
29. `Fact`

### Student services (2)
30. `StudentService`
31. `TuitionProgram`

### Research (3) — 
32. `ResearchUnit`
33. `ResearcherProfile`
34. `ResearchOutput` 

### Finance (5)
35. `TuitionRate`
36. `CostComponent`
37. `ResidencyStatus`
38. `TuitionCohort`
39. `AcademicLevel`

### Graduate process (6) — 
40. `AdmissionProcedure`
41. `ProcessStep`
42. `GraduateAssistantship`
43. `Scholarship`
44. `DegreeRequirement`
45. `AcademicMilestone`

**Total: 45 classes**

---

## Relations

### Object properties (31)
1. `hasPart` — generic containment, forward direction (College→School→Department→Office, University→College)
2. `isPartOf` — inverse of `hasPart`
3. `locatedIn` — AcademicUnit/Office → Location
4. `hasContact` — AcademicUnit/Office → ContactPoint
5. `hasSocialMedia` — AcademicUnit → SocialMediaChannel
6. `offersCredential` — AcademicUnit → Credential
7. `accreditedBy` — College → Accreditation
8. `receivedRecognition` — AcademicUnit/University → Recognition
9. `partneredWith` — University → Organization (external)
10. `holdsRole` — Person → LeadershipRole
11. `hasDivision` — LeadershipRole (Provost) → ProvostDivision
12. `oversees` — LeadershipRole → AcademicUnit
13. `authoredBy` — Announcement/NewsArticle → Office
14. `belongsToSeries` — Policy → PolicySeries
15. `belongsToCategory` — Policy → PolicyCategory
16. `governedByPolicy` — StudentService/StudentOrganization/ProcessStep/DegreeRequirement/AcademicMilestone → Policy
17. `appliesToPopulation` — Policy → PopulationType (Undergraduate/Graduate/MDProgram/Faculty/Staff)
18. `supersedes` — Policy → Policy
19. `administeredBy` — StudentService → Office
20. `appliesToCampus` — StudentService/TuitionRate → BranchCampus/DaytonCampus
21. `associatedWithCollege` — ResearchUnit/TuitionRate → College *(merged belongsToCollege + appliesToCollege)*
22. `produces` — ResearchUnit → ResearchOutput
23. `affiliatedWith` — ResearcherProfile → ResearchUnit
24. `appliesToResidency` — TuitionRate → ResidencyStatus
25. `appliesToCohort` — TuitionRate → TuitionCohort
26. `hasCostComponent` — TuitionRate → CostComponent
27. `precedesStep` — ProcessStep → ProcessStep
28. `hasStep` — AdmissionProcedure → ProcessStep
29. `requiresApprovalFrom` — AcademicMilestone (where milestoneType=Petition) → Person/Office (advisor, chair, dean)
30. `jointlyOfferedBy` — DegreeProgram → Department *(many-to-many)*
31. `appliesToLevel` — TuitionRate → AcademicLevel

### Datatype properties (16)
32. `hasPhone` (on ContactPoint)
33. `hasFax` (on ContactPoint)
34. `hasEmail` (on ContactPoint)
35. `hasPolicyNumber` (on Policy)
36. `lastUpdated` (on Policy)
37. `ratePerCreditHour` (on TuitionRate)
38. `ratePerSemester` (on TuitionRate)
39. `hasFee` (on AcademicMilestone — applies where milestoneType=GraduationApplication or Petition)
40. `hasDeadline` (on ProcessStep)
41. `enrollmentCount` (on University)
42. `numPrograms` (on University)
43. `numColleges` (on University)
44. `providesFunction` (on ProvostDivision)
45. `hasScope` (on LeadershipRole)
46. `outputType` (on ResearchOutput — enum: Publication / Dataset / Project / Activity / Prize / PressClipping)
47. `milestoneType` (on AcademicMilestone — enum: Petition / ThesisOrDissertation / ComprehensiveExam / GraduationApplication)

**Total: 47 relations (31 object properties + 16 datatype properties)**