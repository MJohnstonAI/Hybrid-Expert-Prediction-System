# E0044 · Post-replay bound refinement

The first certificate already cleared 95% on all historical prefixes.
The replay is closed. No changes to forecasts, selectors or targets.
No independent validation credit. This extra analysis targets only a
mathematical relaxation, motivated by the opposing groups in E0039.

The initial certificate lets different mixture components put their
highest-mass lines anywhere. In Main, one component explicitly discounts
the incumbent's top thirteen. Simultaneously attaining each component's
maximum looks especially implausible. Can we bound this incompatibility?

Partition every possible center by its number r of coordinates from
the **favored** residual class (outside incumbent K13 for Main and unseen
in eight for XTRA). For each of the six possible r values, in each
product component separately, choose its top r favored and top 5−r
other weights. The exchange identity proves that the resulting center
maximizes that component within this stratum. Sum weighted maxima
within r, then maximize across feasible r and multiply by twenty.
Intersect this valid upper bound with the original top-twenty bound.
Apply identically to exact-five mass. Costs six small sorts per component
or less. Test on a synthetic mixture by enumerating all centers, then
apply to the archived scorecards without another selection run.

This refinement limits each line to one common group count but still
relaxes identities and interactions among centers. A tighter certificate
cannot improve any actual ticket.
