import { TrendingUp, TrendingDown, AlertTriangle, Brain } from 'lucide-react';
import { Stock } from '@/types/stock';
import { cn } from '@/lib/utils';

interface InvestmentAnalysisProps {
  stock: Stock;
}

type InvestmentRecommendation = 'long-term' | 'short-term' | 'neutral';

export const InvestmentAnalysis = ({ stock }: InvestmentAnalysisProps) => {
  // AI Analysis placeholder function
  const analyzeStock = (stock: Stock): {
    recommendation: InvestmentRecommendation;
    confidence: number;
    reasoning: string[];
    riskLevel: 'low' | 'medium' | 'high';
  } => {
    // Mock AI analysis - replace with actual AI model integration
    const priceChange = stock.changePercent;
    const volume = stock.volume;
    
    // Simple analysis logic (replace with ML model)
    let recommendation: InvestmentRecommendation = 'neutral';
    let confidence = 0;
    let reasoning: string[] = [];
    let riskLevel: 'low' | 'medium' | 'high' = 'medium';

    if (priceChange > 3 && volume > 500000) {
      recommendation = 'long-term';
      confidence = 85;
      reasoning = [
        'Strong positive momentum with high trading volume',
        'Price trend indicates sustainable growth pattern',
        'Market sentiment appears favorable for extended holding'
      ];
      riskLevel = 'low';
    } else if (priceChange < -3) {
      recommendation = 'short-term';
      confidence = 78;
      reasoning = [
        'Current downtrend suggests short-term volatility',
        'May present buying opportunity for quick gains',
        'Long-term outlook requires further market stabilization'
      ];
      riskLevel = 'high';
    } else {
      recommendation = 'neutral';
      confidence = 65;
      reasoning = [
        'Price movement within normal trading range',
        'Market conditions show mixed signals',
        'Consider broader market trends before investing'
      ];
      riskLevel = 'medium';
    }

    return { recommendation, confidence, reasoning, riskLevel };
  };

  const analysis = analyzeStock(stock);

  const getRecommendationConfig = () => {
    switch (analysis.recommendation) {
      case 'long-term':
        return {
          icon: TrendingUp,
          color: 'text-green-400',
          bgColor: 'bg-green-400/10',
          borderColor: 'border-green-400/20',
          title: 'Good for Long-term Investment',
          subtitle: 'Strong fundamentals suggest sustained growth potential'
        };
      case 'short-term':
        return {
          icon: TrendingDown,
          color: 'text-yellow-400',
          bgColor: 'bg-yellow-400/10',
          borderColor: 'border-yellow-400/20',
          title: 'Short-term Trading Opportunity',
          subtitle: 'Current volatility may suit short-term strategies'
        };
      default:
        return {
          icon: AlertTriangle,
          color: 'text-blue-400',
          bgColor: 'bg-blue-400/10',
          borderColor: 'border-blue-400/20',
          title: 'Neutral Outlook',
          subtitle: 'Mixed signals require careful consideration'
        };
    }
  };

  const config = getRecommendationConfig();
  const IconComponent = config.icon;

  return (
    <div className="glass-card p-6">
      <div className="flex items-center space-x-2 mb-6">
        <Brain className="h-5 w-5 text-primary" />
        <h3 className="text-lg font-semibold">AI Investment Analysis</h3>
      </div>

      {/* Main Recommendation */}
      <div className={cn(
        "rounded-lg p-4 mb-6 border",
        config.bgColor,
        config.borderColor
      )}>
        <div className="flex items-center space-x-3 mb-3">
          <div className={cn("p-2 rounded-full", config.bgColor)}>
            <IconComponent className={cn("h-5 w-5", config.color)} />
          </div>
          <div>
            <h4 className={cn("font-semibold", config.color)}>{config.title}</h4>
            <p className="text-sm text-muted-foreground">{config.subtitle}</p>
          </div>
        </div>
        
        <div className="flex items-center justify-between">
          <span className="text-sm text-muted-foreground">AI Confidence</span>
          <div className="flex items-center space-x-2">
            <div className="w-20 bg-muted rounded-full h-2">
              <div 
                className={cn("h-2 rounded-full", config.color.replace('text-', 'bg-'))}
                style={{ width: `${analysis.confidence}%` }}
              />
            </div>
            <span className={cn("text-sm font-medium", config.color)}>
              {analysis.confidence}%
            </span>
          </div>
        </div>
      </div>

      {/* Analysis Details */}
      <div className="space-y-4">
        <div>
          <h5 className="font-medium mb-2 text-foreground">Key Analysis Points</h5>
          <ul className="space-y-2">
            {analysis.reasoning.map((reason, index) => (
              <li key={index} className="text-sm text-muted-foreground flex items-start space-x-2">
                <div className="w-1.5 h-1.5 bg-primary rounded-full mt-2 flex-shrink-0" />
                <span>{reason}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="flex items-center justify-between p-3 bg-muted/30 rounded-lg">
          <span className="text-sm font-medium">Risk Level</span>
          <span className={cn(
            "text-sm font-medium px-2 py-1 rounded-full",
            analysis.riskLevel === 'low' ? 'bg-green-400/20 text-green-400' :
            analysis.riskLevel === 'medium' ? 'bg-yellow-400/20 text-yellow-400' :
            'bg-red-400/20 text-red-400'
          )}>
            {analysis.riskLevel.toUpperCase()}
          </span>
        </div>
      </div>

      <div className="mt-6 p-3 bg-muted/30 rounded-lg">
        <p className="text-xs text-muted-foreground">
          <strong>Disclaimer:</strong> This analysis is generated by AI for demonstration purposes. 
          Always conduct your own research and consult financial advisors before making investment decisions.
        </p>
      </div>
    </div>
  );
};