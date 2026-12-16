> ## Documentation Index
> Fetch the complete documentation index at: https://docs.snowflake.com/llms.txt
> Use this file to discover all available pages before exploring further.

# Model availability for Snowflake Cortex AI

This feature is not available in the People's Republic of China.

- [Cortex AI Functions](/user-guide/snowflake-cortex/aisql)
- [Cortex REST API](/user-guide/snowflake-cortex/cortex-rest-api)
- [Cortex Agents](/user-guide/snowflake-cortex/cortex-agents)
- [Cross-region inference](/user-guide/snowflake-cortex/cross-region-inference)
- [SHOW CORTEX BASE MODELS](/sql-reference/sql/show-cortex-base-models)

Snowflake offers a wide range of models across different regions and products. The two sections below outline:

- [Product availability](#label-cortex-model-availability-by-product): which products support each model, and at what release stage. A model can be GA in one product and in preview in another.
- [Regional availability](#label-cortex-model-availability-by-region): which clouds and regions each model runs in.

Run `SHOW CORTEX BASE MODELS IN SCHEMA SNOWFLAKE.MODELS` to see the models your current role can use, including their release stage and cross-region scopes. See [SHOW CORTEX BASE MODELS](/sql-reference/sql/show-cortex-base-models).

%cm% GA. \* Public preview. \*\* Private preview, available only to accounts that Snowflake has enabled. Legacy: only accounts that already used the model can keep calling it, until its end-of-life date. See [Model lifecycle: legacy and end-of-life](/user-guide/snowflake-cortex/aisql-regional-availability#label-cortex-model-lifecycle). Preview models aren't suitable for production workloads. A blank cell means the model isn't available there.

† Azure US FedRAMP High Plus accounts reach these models through cross-region inference, with processing on AWS in the United States. See [US FedRAMP High and DoD gov regions](/user-guide/snowflake-cortex/cross-region-inference#label-cortex-cross-region-fedramp-dod).

<a id="label-cortex-model-availability-by-product"></a>

## Product availability

### Anthropic

<div className="colwidths-given">

  <colgroup>
    <col style={{width: "28%"}} />
    <col style={{width: "14.4%"}} />
    <col style={{width: "14.4%"}} />
    <col style={{width: "14.4%"}} />
    <col style={{width: "14.4%"}} />
    <col style={{width: "14.4%"}} />
  </colgroup>
  <thead>
    <tr>
      <th>Model</th>
      <th>AI Functions</th>
      <th>Cortex Inference</th>
      <th>Cortex Agents / CoWork</th>
      <th>Agent Evaluations</th>
      <th>CoCo</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>`claude-opus-5-5`</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td></td>
      <td>%cm%</td>
    </tr>
    <tr>
      <td>`claude-sonnet-5-5`</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td></td>
      <td>%cm%</td>
    </tr>
    <tr>
      <td>`claude-haiku-5-5`</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td></td>
      <td>%cm%</td>
    </tr>
    <tr>
      <td>`claude-fable-5-2`</td>
      <td>\*\*</td>
      <td>\*\*</td>
      <td>\*\*</td>
      <td></td>
      <td>\*\*</td>
    </tr>
    <tr>
      <td>`claude-fable-5-1`</td>
      <td>\*\*</td>
      <td>\*\*</td>
      <td>\*\*</td>
      <td></td>
      <td>\*\*</td>
    </tr>
    <tr>
      <td>`claude-fable-5`</td>
      <td>\*\*</td>
      <td>\*\*</td>
      <td>\*\*</td>
      <td></td>
      <td>\*\*</td>
    </tr>
    <tr>
      <td>`claude-opus-5`</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td></td>
      <td>%cm%</td>
    </tr>
    <tr>
      <td>`claude-sonnet-5`</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td></td>
      <td>%cm%</td>
    </tr>
    <tr>
      <td>`claude-opus-4-8`</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td></td>
      <td>%cm%</td>
    </tr>
    <tr>
      <td>`claude-opus-4-7`</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td></td>
      <td>%cm%</td>
    </tr>
    <tr>
      <td>`claude-opus-4-6`</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td></td>
      <td>%cm%</td>
    </tr>
    <tr>
      <td>`claude-sonnet-4-6`</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
    </tr>
    <tr>
      <td>`claude-opus-4-5`</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td></td>
      <td>%cm%</td>
    </tr>
    <tr>
      <td>`claude-sonnet-4-5`</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
    </tr>
    <tr>
      <td>`claude-haiku-4-5`</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td>%cm%</td>
      <td></td>
      <td>%cm%</td>
    </tr>
  </tbody>

</div>

<a id="label-cortex-model-availability-product-deepseek"></a>

### Moonshot AI

<div className="colwidths-given">

  <colgroup>
    <col style={{width: "28%"}} />
    <col style={{width: "14.4%"}} />
    <col style={{width: "14.4%"}} />
    <col style={{width: "14.4%"}} />
    <col style={{width: "14.4%"}} />
    <col style={{width: "14.4%"}} />
  </colgroup>
  <thead>
    <tr>
      <th>Model</th>
      <th>AI Functions</th>
      <th>Cortex Inference</th>
      <th>Cortex Agents / CoWork</th>
      <th>Agent Evaluations</th>
      <th>CoCo</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>`kimi-k3`</td>
      <td>\*</td>
      <td>\*</td>
      <td>\*</td>
      <td></td>
      <td>\*</td>
    </tr>
    <tr>
      <td>`kimi-k3.1-pro`</td>
      <td>\*</td>
      <td>\*</td>
      <td></td>
      <td></td>
      <td></td>
    </tr>
  </tbody>

</div>

<a id="label-cortex-model-availability-product-nvidia"></a>

### Z.ai

<div className="colwidths-given">

  <colgroup>
    <col style={{width: "28%"}} />
    <col style={{width: "14.4%"}} />
    <col style={{width: "14.4%"}} />
    <col style={{width: "14.4%"}} />
    <col style={{width: "14.4%"}} />
    <col style={{width: "14.4%"}} />
  </colgroup>
  <thead>
    <tr>
      <th>Model</th>
      <th>AI Functions</th>
      <th>Cortex Inference</th>
      <th>Cortex Agents / CoWork</th>
      <th>Agent Evaluations</th>
      <th>CoCo</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>`glm-5.3`</td>
      <td>\*</td>
      <td>\*</td>
      <td>\*</td>
      <td></td>
      <td></td>
    </tr>
    <tr>
      <td>`glm-5.4`</td>
      <td></td>
      <td>\*</td>
      <td></td>
      <td></td>
      <td></td>
    </tr>
  </tbody>

</div>

<a id="label-cortex-model-availability-by-region"></a>
