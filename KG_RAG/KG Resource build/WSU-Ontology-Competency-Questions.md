## 1. Organizational Structure

1. **What colleges, schools, and branch campuses make up Wright State University, and which departments belong to each college?**
   *Source: Colleges and Schools; Directories.* → Classes: `University`, `College`, `School`, `Department`, `BranchCampus`; relation `hasPart`/`belongsToCollege`.

2. **Which academic department is responsible for a given degree program (e.g., which department offers the Bachelor of Science in Computer Science)?**
   *Source: A-Z Index; Directories.* → `Department`, `DegreeProgram`, relation `offers`.

3. **What is the physical location (building/room), phone number, and email contact for a given department or office?**
   *Source: Directories.* → `Department`/`Office`, properties `hasLocation`, `hasPhone`, `hasEmail`.

4. **Which schools sit beneath the College of Health, Education, and Human Services, and which departments sit beneath each school?**
   *Source: Colleges and Schools; Directories.* → Multi-level containment: `College` → `School` → `Department`.

5. **What administrative divisions and offices report to the Office of the Provost?**
   *Source: Office of the Provost.* → `AdministrativeOffice`, relation `reportsTo`(Provost).

## 2. Degree, Program, and Certificate Offerings

6. **What types of academic credentials does WSU offer (e.g., minor, undergraduate certificate, graduate certificate, bachelor's, master's, doctoral, microcredential), and which department/college grants each type?**
   *Source: A-Z Index.* → `CredentialType` (subclasses: `Minor`, `Certificate`, `Bachelor'sDegree`, `Master'sDegree`, `DoctoralDegree`), relation `grantedBy`.

7. **Which degree programs are jointly offered or cross-listed between two departments or colleges (e.g., Neuroscience, Cell Biology, and Physiology spanning Science & Mathematics and the Boonshoft School of Medicine)?**
   *Source: A-Z Index; Directories; Research portal.* → relation `jointlyOfferedBy` (many-to-many `Department`–`DegreeProgram`).

## 3. Governance and Leadership

8. **Who holds a given university leadership role (e.g., Provost, President), and what is the scope of their responsibility?**
   *Source: Office of the Provost; About.* → `LeadershipRole`, `Person`, relations `holdsRole`, `hasScope`.

9. **What administrative divisions exist under the Office of the Provost (e.g., Academic Affairs, Faculty Affairs, Research and Innovation), and what resources or functions does each provide?**
   *Source: Office of the Provost.* → `ProvostDivision`, relation `provides`(`Resource`/`Function`).

10. **What is Wright State's basic institutional profile (founding namesake, student enrollment, number of colleges, number of academic programs, campus locations)?**
    *Source: About.* → `Institution` with data properties `enrollmentCount`, `numPrograms`, `foundingReference`.

## 4. University Policy

11. **What university policies exist within a given policy series (e.g., Series 3000 – Students, Series 5000 – Graduate Students and Programs), and what is each policy's number and title?**
    *Source: Policy Index.* → `Policy`, `PolicySeries`, relations `belongsToSeries`, `hasPolicyNumber`.

12. **Which university policy governs a specific procedural topic (e.g., academic integrity, course registration, tuition refunds, FERPA/student privacy)?**
    *Source: Policy Index; Student Handbook.* → relation `governs`(`Policy`, `Topic`).

13. **Which policies apply specifically to graduate students versus undergraduate students versus the Boonshoft School of Medicine?**
    *Source: Policy Index; Graduate Programs Policies.* → subclassing `Policy` by `AppliesToPopulation` (`UndergraduateStudent`, `GraduateStudent`, `MDProgramStudent`).

14. **When was a given policy most recently updated, and what are the most recently revised policies university-wide?**
    *Source: Policy Index.* → data property `lastUpdated` on `Policy`.

## 5. Student Affairs and the Student Handbook

15. **What student services (e.g., counseling, disability services, career services, financial aid) are available to WSU students, and which office administers each service?**
    *Source: Student Handbook.* → `StudentService`, relation `administeredBy`(`Office`).

16. **What policies and procedures govern student conduct, organizations, and general campus life (e.g., Code of Student Conduct, posting policy, alcohol policy)?**
    *Source: Student Handbook; Policy Index.* → relation `governsConductOf`(`Policy`, `StudentOrganization`/`Student`).

## 6. Tuition, Fees, and Financing

17. **What is the tuition rate for a given student category (undergraduate vs. graduate, Ohio resident vs. non-resident, Wright Guarantee cohort vs. non-guarantee), and which college or program does that rate apply to?**
    *Source: Tuition and Fees.* → `TuitionRate` with properties `appliesToResidency`, `appliesToCredentialLevel`, `appliesToCollege`, `ratePerSemester`.

18. **What additional costs (housing, meal plan, required fees) are bundled with tuition under the Wright Guarantee Tuition Program, and how do the total costs compare across resident/non-resident and commuter/on-campus categories?**
    *Source: Tuition and Fees; Student Handbook.* → `CostComponent` (`Housing`, `MealPlan`, `RequiredFee`), relation `partOfTotalCost`.

## 7. Research

19. **What research units (departments/programs) exist at WSU, which college does each belong to, and what research output (publications, datasets, projects, activities, prizes) is associated with each unit?**
    *Source: Research portal.* → `ResearchUnit`, `ResearchOutput` (subclasses `Publication`, `Dataset`, `Project`, `Activity`, `Prize`), relations `belongsToCollege`, `produces`.

## 8. Graduate Admission and Degree Requirements

20. **What is the step-by-step admission and graduation procedure for a graduate student (application, transcripts, fees, program of study, thesis/dissertation, commencement), and which university policy governs each step?**
    *Source: Graduate Programs Policies and Procedures.* → `ProcessStep`, relation `precedesStep`, `governedByPolicy`.

---

