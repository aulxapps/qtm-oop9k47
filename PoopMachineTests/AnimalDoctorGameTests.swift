import XCTest
@testable import PoopMachine

/// `animalDoctor` (AnimalDoctorScene): native twin of scripts/check_animalDoctor.py.
final class AnimalDoctorGameTests: XCTestCase {
    func testPlans() {
        StepsProof.play(AnimalDoctorGame.plans)
        for step in AnimalDoctorGame.plans.joined() {
            XCTAssertNotNil(AnimalDoctorGame.lines[step.id], step.id)
            switch step.kind {
            case .carry(let items): for i in items { XCTAssertNotNil(AnimalDoctorGame.standIns[i], i) }
            case .tap: XCTAssertNotNil(AnimalDoctorGame.tools[step.id].flatMap { AnimalDoctorGame.toolStandIns[$0] }, step.id)
            }
        }
    }
}
