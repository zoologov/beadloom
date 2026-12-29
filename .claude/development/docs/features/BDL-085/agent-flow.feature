# BDL-085 process extension. Draft acceptance criteria, no production step bindings yet.
# Exercise the same four verbs with no native commands, editor hooks or vendor files.
Feature: Every selected client executes the same project workflow
  Background:
    Given the trusted project binding determines enrolment independently of the caller
    And the contract separates guidance, required transitions and advisory checks

  Scenario Outline: A caller can use the full workflow with no client registration
    Given a new enrolled project with one verified authority and a pinned policy
    And all three mandatory controls pass without editor or skill configuration
    And the caller is "<surface>"
    When the caller requests the following four operations
      | entry       | selector                    | first observable result           |
      | task-init   | ORD-17 and the order module | Explore and a scope decision      |
      | coordinator | approved item ORD-18        | validated next wave and its owner |
      | checkpoint  | claimed task shop-93c       | version and proposed destinations |
      | templates   | BRIEF                       | a preview and source versions     |
    Then all four use the same policy digest as the portable reference
    And each authorised transition gives the same durable effects as the reference
    And the same blocked action has the same reason on every route
    And no operation installs or modifies a client configuration

    Examples:
      | surface            |
      | Claude Code shell  |
      | Codex shell        |
      | Cursor terminal    |
      | unknown shell tool |
      | human terminal     |
      | optional MCP only  |

  Scenario: Nothing reads the first instruction automatically
    Given the caller ignored AGENTS.md and has no editor hooks
    When the caller submits a claim without a context receipt
    Then no claim or file changes and the refusal names the scoped flow invocation
    When the caller reads the project and task by ID
    Then Beadloom returns the current obligations and a bound receipt
    And the receipt makes no claim that the caller understood the text

  Scenario: Bare commands discover the next input without side effects
    Given several ready assignments and no selected task
    When the operator invokes beadloom flow and each of the four bare verbs in JSON mode
    Then the root reports the project, capabilities and command registry
    And task-init, coordinator and checkpoint report the missing selectors
    And templates lists the available forms
    And the commands neither wait for input nor claim the first task

  Scenario Outline: The receipt cannot be used to authorise an unrelated write
    Given a scoped read of shop-93c under the current policy
    When a new mutation presents <receipt>
    Then Beadloom refuses the operation before any external write
    And the caller is told how to obtain the permitted context

    Examples:
      | receipt                          |
      | another actor's receipt          |
      | a receipt for a different task   |
      | a receipt for a retired policy   |
      | an expired receipt               |
      | a forged reference               |
      | a receipt from an old claim      |
      | a revoked workspace's receipt    |

  Scenario: A single policy change reaches all roles and callers
    Given all five roles have the project duty to record skipped checks
    When the maintainer changes that duty once in the common layer
    Then each caller resolves the new obligation and its source
    And omitting the evidence prevents role completion on CLI and MCP

  Scenario: Neutral setup leaves client settings alone
    Given a user-owned CLAUDE.md, AGENTS.md and existing editor settings
    When portable setup, refresh and config-check repair each run twice
    Then no vendor directory, skill registration or home-directory file is written
    And original human instructions and Beads sections are byte-identical
    And a CLI-only caller can start with none of those files present

  Scenario: Upgrade preserves the previously shared project rules
    Given the legacy Claude project fragment also supplies shared rules to Cursor
    When the maintainer performs the verified project-wide conversion
    Then every common rule is resolved once without requiring a Claude client
    And the converted project runs without old client files or the migration tool
    And a second conversion of the same version changes nothing

  Scenario: One cutover preserves existing tasks and all planning documents
    Given the planning tree includes a roadmap, features, archived work and an issue log
    And an unfinished task has a claim, dependencies, comments and uncommitted changes
    When the converter switches the project to the neutral planning root
    Then every document has one destination and every active link resolves
    And all task IDs, dependencies, owners, comments, decisions and pending edits survive
    And a fresh inspection by ID returns the same next step with a new authority epoch
    And an attempt to write with the old authority cannot change the project

  Scenario Outline: An unsafe conversion cannot begin
    Given the conversion inventory reports <gap>
    When an operator requests the project-wide switch
    Then no new installation is activated and the failing prerequisite is named
    And the old project data remains intact

    Examples:
      | gap                                                         |
      | a backup containing Git history but missing untracked work    |
      | a tracker export that disagrees with the live tracker         |
      | a failed restore on the isolated copy                         |
      | two source paths map to the same destination                  |
      | a managed setting mixed with an unidentified manual edit      |
      | another writer still able to change the project               |
      | a source file changed since the approved preview              |

  Scenario Outline: Interrupted conversion never enables two writers
    Given a frozen project with a verified backup and a recorded conversion
    When the process stops <point>
    Then both installations refuse normal writes until verified recovery
    When the operator resumes that conversion from recorded effects
    Then exactly one root and one writer become active after all controls pass
    And the same task graph, approvals and local edits are present exactly once

    Examples:
      | point                                          |
      | after staging documents but before rebinding    |
      | after rebinding but before activation           |
      | after activation but before final verification  |

  Scenario: Rollback restores the original installation from the backup
    Given conversion failed and a newer local edit exists
    When the operator fences all writers and restores the verified backup
    Then the newer edit is preserved separately for reconciliation
    And the original release, working tree, configuration and tracker agree
    And external changes are reconciled before one writer is allowed to resume
    And the new release has no switch for running the old process

  Scenario: A fresh and a converted installation expose the same workflow
    Given equivalent policies and the installed release without the converter
    When the operator lists commands and MCP tools and runs setup, refresh and repair
    Then both installations expose the same four workflow commands
    And the generic bridge has only work_inspect and work_apply for this workflow
    And old process tools, client setup commands and managed editor hooks stay absent
    And unrelated commands, user files and human-owned settings remain intact

  Scenario Outline: Conflicting configuration cannot silently weaken the workflow
    Given <condition>
    When an adopter requests an upgrade
    Then setup names the conflict and preserves all disputed files
    And a mandatory obligation cannot be removed by the upgrade

    Examples:
      | condition                                                      |
      | the legacy and proposed project rule fragments differ            |
      | a managed file has changed since its last recorded generation    |
      | a local override attempts to waive a required review             |
      | an inherited instruction has no disposition or owner             |
      | a Python-only rule appears in an unrelated stack                 |
      | a project-only rule appears in the shipped core                  |
      | a legacy command still requires a shared writable checkout       |
      | the proposed project fragment would discard a human addition     |
      | an unresolved mandatory guard would become a warning             |

  Scenario: Every migration group is traceable after a neutral upgrade
    Given the baseline instructions, project overlays, four commands and five role files
    When the maintainer runs a read-only migration preview against a copy
    Then every baseline line belongs to a migration group
    And each obligation names its source, destination and verification method
    And the report separates approved replacements from unresolved conflicts
    And the original source bytes, tracker state and client settings are unchanged

  Scenario: Historical information cannot override a current capability
    Given a legacy example says export version 1 and the installed exporter declares 2
    When a caller asks for current federation guidance
    Then the active reference uses version 2 and identifies the implementation source
    And the historical example remains available only as migration evidence

  Scenario Outline: The same project records are mandatory on each route
    Given a new <project> project using the <route> route without client files
    When trusted setup provisions the project and the operator starts planning
    Then the project has ROADMAP.md, Issues.md and a bound Issues directory
    And the templates include ROADMAP, ISSUES and ISSUE without local product names
    And the planner must link the work to an approved outcome before activation
    And the project may start with an empty index and no observations

    Examples:
      | project          | route |
      | order service    | full  |
      | library          | BRIEF |
      | documentation    | BRIEF |

  Scenario: An observation can precede implementation approval
    Given a planner finds a missing requirement before an assignment exists
    When the planner records the observation in the scope submission
    Then the writer records the issue with its project key and evidence
    And no implementation task, priority change or approval is implied

  Scenario: A checkpoint with no new observations still reconciles both records
    Given an assigned task has no change to strategy, status, blockers or known findings
    When the caller submits a checkpoint with an explicit empty issues list
    Then the authority verifies both project records and names the versions checked
    And neither record is rewritten and no issue number is allocated
    And omitting the issues field is rejected

  Scenario: A new client inherits the problem and the approved goal
    Given an independent review of ORD-17 reports a refunded order counted as zero at B
    When the authority records the finding and a replacement executor inspects the task
    Then it resolves the approved outcome and one issue with the expected count of one
    And retrying the same request creates no additional record
    And a verified correction at C keeps the same number and original evidence
    And the roadmap cannot claim a merge or release on test evidence alone

  Scenario: A failed index write cannot silently lose an observation
    Given a numbered issue was written but its index update failed
    When the sender attempts to offer the checkpoint
    Then the authority blocks the transfer and identifies the partial effect
    When the original request resumes after repair
    Then one record and one matching index entry exist for the original number

  Scenario Outline: Mandatory project reconciliation blocks an invalid result
    Given all required code checks pass and <problem>
    When a caller requests completion through the CLI or generic bridge
    Then the workflow Gate identifies the missing or contradictory evidence
    And the item stays open

    Examples:
      | problem                                                          |
      | the roadmap is missing                                           |
      | the approved outcome has been silently reprioritised              |
      | a roadmap milestone contradicts the verified delivery state       |
      | the Issues collection was removed from configuration              |
      | a numbered record has no matching index entry                     |
      | a claimed fix has no current evidence                             |
      | a required finding was omitted by an empty checkpoint list        |
      | an acceptance blocker was deferred without an authorised decision |

  Scenario: An unrelated issue does not block delivery
    Given all required evidence for an item is verified
    And an issue owned by an unrelated outcome is still open
    When the coordinator reconciles both records
    Then the unrelated issue stays open without blocking the current item

  Scenario: Conversion preserves issues that predate allocation
    Given old descriptions, separate number reservations and an archive
    And some original entries predate reservations
    When the operator converts them into the common Issues collection
    Then historical numbers, bodies, dispositions and work links survive
    And no invented owner or duplicate reservation appears
    And the index agrees with the canonical records after regeneration

  Scenario: A new client resumes the full approval route
    Given Explore produced a scope with two participating nodes
    And the owner approved the scope, PRD and RFC in Claude Code
    When Codex invokes task-init for the same key
    Then Codex resumes at CONTEXT and PLAN without creating assignments
    When a client tries to create the graph before both documents are approved
    Then the operation is refused without creating any assignment
    When the owner approves the exact CONTEXT and PLAN together
    And the same creation request reaches the CLI and MCP
    Then the tracker holds one parent and the approved children and edges
    And ACTIVE contains the allocated IDs exactly once

  Scenario: A small task also needs approval before allocation
    Given the selected route uses a BRIEF
    When an agent writes Approved in the BRIEF and sends create directly
    Then the authority refuses creation without an authenticated owner decision
    When the owner approves the actual BRIEF and the task scope changes
    Then the old approval cannot activate the edited task

  Scenario: Multiple assignments of one role survive coordinator restart
    Given the approved parent has Dev assignments "dev-search" and "dev-orders"
    And Test depends on both Dev assignments
    When the coordinator resumes after "dev-search" closes
    Then both Dev IDs are recovered separately and only "dev-orders" is ready among the children
    And Test becomes eligible only after "dev-orders" also closes

  Scenario: A coordinator restarts between waves
    Given a Dev assignment is already claimed and an independent assignment is ready
    And both assignments appear in the approved plan
    When a new session resumes the coordinator without native subagents
    Then it preserves the current claim and verification owner
    And it offers only permitted sequential work
    And Test cannot start before all required Dev work completes
    And Review cannot start before Test
    And the local Tech Writer can start after independent approval without the retired CI bot

  Scenario: A coordinator does not reset a repair budget on client change
    Given the initial documentation check failed
    And two of the three allowed documentation repair attempts were consumed
    When the coordinator resumes in another client and the third attempt fails
    Then the failed refs and evidence remain visible
    And no fourth automatic attempt or push is permitted

  Scenario: A checkpoint becomes due without a timer hook
    Given the project requires a checkpoint after five observable work steps or thirty minutes
    And the client cannot deliver a timer event
    When the next managed write arrives thirty-one minutes after the last checkpoint
    Then the authority requires a checkpoint before further progress
    And it reports the unobserved interval
    And a successful checkpoint opens the next permitted action once

  Scenario Outline: Mandatory guards run inside the transition without an editor
    Given the caller has no hooks or client plugin
    And <condition>
    When the caller requests the next managed transition
    Then the result is <result>
    And the report names the rule, coverage and enforcement point

    Examples:
      | condition                                                       | result                         |
      | the task belongs to another writer                              | a claim conflict               |
      | a direct edit lies outside approved scope                       | refused on candidate comparison |
      | mandatory pre-write isolation is unavailable                    | write role unavailable         |
      | the caller reports an unverified test success                   | missing verified evidence      |
      | a required project check has no configured provider             | blocked with missing capability |
      | a mandatory guard raises or times out                           | an error with no advancement   |
      | the caller submits a review via the checkpoint command          | rejected before any write      |

  Scenario: An interrupted mandatory hook resumes without duplicating effects
    Given a tracker comment was persisted and the required ACTIVE hook failed
    When the operator restarts the coordinator and retries the same request
    Then the writer reconciles the recorded comment before projecting ACTIVE
    And one checkpoint is confirmed and the next role becomes eligible only once

  Scenario Outline: Git hook installation is observable and never grants acceptance
    Given <layout>
    When hook installation is requested
    Then the report shows <result>
    And an inaccessible hook cannot be reported as verified
    And no user hook is overwritten
    And the protected decision still verifies evidence independently

    Examples:
      | layout                                     | result                               |
      | a default Git checkout                     | the invocation probe at the real path |
      | a repository with a custom hooks directory | the effective path or a named refusal |
      | a linked worktree                          | the effective worktree path           |
      | a conflicting pre-existing hook            | an ownership conflict                 |
      | a project with no Git metadata             | no Git interception available         |

  Scenario Outline: All three controls are necessary for the first managed write
    Given a project configured for managed work with an authorised planner
    And transitions are <transitions>, integration is <integration> and isolation is <isolation>
    When the planner requests admission to submit a first scope draft
    Then the authority reports "<admission>" before any planning or tracker effect
    And only an eligible request may proceed to action-specific checks
    And diagnostics and authorised template previews remain available

    Examples:
      | transitions | integration | isolation | admission |
      | PASS        | PASS        | PASS      | eligible  |
      | PASS        | PASS        | FAIL      | blocked   |
      | PASS        | FAIL        | PASS      | blocked   |
      | PASS        | FAIL        | FAIL      | blocked   |
      | FAIL        | PASS        | PASS      | blocked   |
      | FAIL        | PASS        | FAIL      | blocked   |
      | FAIL        | FAIL        | PASS      | blocked   |
      | FAIL        | FAIL        | FAIL      | blocked   |

  Scenario Outline: Unproven protection cannot authorise work
    Given a configured project where <gap>
    When a client attempts to submit a plan or claim an assignment through CLI or MCP
    Then the authority names the gap and issues no writable action
    And no draft, claim, tracker record or project file is changed

    Examples:
      | gap                                                               |
      | a required transition guard is skipped                             |
      | the protected verifier is disabled                                 |
      | Git is missing in v1                                               |
      | a linked worktree shares the writer's unrestricted privileges      |
      | the executor holds publication credentials                         |
      | the client supplies its own isolation confirmation                 |
      | a required host proof is stale                                     |
      | the provider cannot verify revocation                              |

  Scenario: Three controls do not replace stage-specific approvals
    Given all three controls pass and the owner has not approved the plan
    When the caller submits a direct creation request
    Then the authority refuses allocation and names the missing decision
    And no tracker assignment exists

  Scenario Outline: The host blocks direct access outside the workspace
    Given a disposable fixture with protected canaries and an isolated executor
    When <actor> attempts to write the canaries outside the allowed workspace
    Then the host denies the write even with all client and Git hooks absent
    And the protected tree, shared Git refs, tracker, policy and other workspaces are unchanged
    And no writer, signing or publishing credentials are exposed

    Examples:
      | actor                      |
      | the role executor          |
      | its child process          |
      | a candidate test command   |

  Scenario: Protected state remains unchanged by an invalid submission
    Given the executor has a scratch checkout and no access to the protected writer
    When a patch includes an undeclared file
    Then the trusted writer refuses it before updating the protected tree
    And the scratch change is not described as an intercepted edit

  Scenario: A transfer retires the previous workspace
    Given Dev has a verified private workspace containing checkpoint 12
    When the sender offers it and a verified recipient accepts
    Then the original writer generation is revoked before reassignment
    And only the recipient can submit changes from the new workspace
    And the previous client's receipt cannot advance the assignment

  Scenario Outline: Losing a control during work freezes the operation
    Given an enrolled assignment with a confirmed comment and a pending ACTIVE update
    When the authority loses <control> before writing ACTIVE
    Then the operation stays partial and further work is frozen
    And the authority preserves the comment and revokes existing write access
    When all three controls are restored and the operator reconciles the recorded effects
    Then fresh inspection and authorisation allow only the missing effect to run
    And exactly one checkpoint is confirmed

    Examples:
      | control              |
      | transition authority |
      | protected integration |
      | isolation            |

  Scenario: Integration checks the final bytes after a successful review
    Given the trusted writer submitted a verified candidate to the protected verifier
    And review and CI passed for that candidate
    When the base changes before the authorised integration
    Then the target update is refused until the new candidate is verified
    And the old success cannot be used for completion

  Scenario: Skipping the local workflow cannot produce an accepted candidate
    Given the protected project requires a workflow decision
    And a candidate was produced without any Beadloom commands or Git hooks
    When the candidate reaches the protected integration boundary
    Then missing workflow evidence stops integration
    And a neutral or skipped job cannot replace an explicit passing decision

  Scenario: A late claim cannot certify changes made before the process began
    Given the first inspection finds an existing patch inside the requested scope
    And the project requires a failing test recorded before implementation
    When the executor claims the task after the edit and submits a passing test
    Then the existing patch remains attributed to its original state
    And acceptance is refused for missing prior evidence
    And no unrelated local edit is changed

  Scenario Outline: The Gate evaluates evidence independently of the client
    Given the workflow step is mandatory for this project
    And <condition>
    When a clean CI runner evaluates the proposed candidate without the local tracker
    Then the workflow step reports "<outcome>" and the reason
    And the Gate exits <code>
    And no required remote job depends on its own final result

    Examples:
      | condition                                                      | outcome | code |
      | the verified evidence covers all current workflow obligations   | PASS    | 0    |
      | the candidate contains a file outside the approved scope        | FAIL    | 1    |
      | the only review refers to an earlier revision                   | FAIL    | 1    |
      | the PR deletes the mandatory policy without approval            | FAIL    | 1    |
      | only an untrusted evidence file from the PR exists              | ERROR   | 1    |
      | the trusted evidence provider is unavailable                    | ERROR   | 1    |
      | sealed workspace evidence is missing                            | ERROR   | 1    |
      | the isolation record refers to a different candidate            | FAIL    | 1    |

  Scenario: Local Gate success does not close an item
    Given the local Gate passed and the suite is a separate required job
    When an agent asks to complete the item before that job reports
    Then the item stays open and the missing check is named
    And a successful check from an earlier head cannot satisfy it

  Scenario: An unconverted project cannot run an older workflow in the new release
    Given the trusted binding requires a project-wide conversion
    When a caller attempts a workflow mutation in the new release
    Then the result is unavailable with reason "migration_required"
    And inspection and migration diagnostics remain available
    And no old tool, fallback writer or passing workflow result is available
