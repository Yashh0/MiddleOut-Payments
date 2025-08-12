import { PrismaClient, Payment, PaymentStatus } from '@prisma/client';

const prisma = new PrismaClient();

export interface CreatePaymentData {
  userId: string;
  amount: number;
  currency?: string;
  description?: string;
}

export interface PaymentFilters {
  userId?: string;
  status?: string;
  page?: number;
  limit?: number;
}

export interface PaginationOptions {
  page: number;
  limit: number;
}

export class PaymentService {
  async getAllPayments(filters: PaymentFilters = {}): Promise<Payment[]> {
    const { userId, status, page = 1, limit = 10 } = filters;
    const skip = (page - 1) * limit;

    const where: any = {};
    
    if (userId) {
      where.userId = userId;
    }
    
    if (status) {
      where.status = status as PaymentStatus;
    }

    return await prisma.payment.findMany({
      where,
      include: {
        user: true,
      },
      orderBy: {
        createdAt: 'desc',
      },
      skip,
      take: limit,
    });
  }

  async getPaymentById(id: string): Promise<Payment | null> {
    return await prisma.payment.findUnique({
      where: { id },
      include: {
        user: true,
      },
    });
  }

  async createPayment(data: CreatePaymentData): Promise<Payment> {
    // Validate user exists
    const user = await prisma.user.findUnique({
      where: { id: data.userId },
    });

    if (!user) {
      throw new Error('User not found');
    }

    // Validate amount
    if (data.amount <= 0) {
      throw new Error('Amount must be greater than 0');
    }

    return await prisma.payment.create({
      data: {
        userId: data.userId,
        amount: data.amount,
        currency: data.currency || 'USD',
        description: data.description,
        status: PaymentStatus.PENDING,
      },
      include: {
        user: true,
      },
    });
  }

  async updatePaymentStatus(id: string, status: string): Promise<Payment | null> {
    // Validate status
    if (!Object.values(PaymentStatus).includes(status as PaymentStatus)) {
      throw new Error('Invalid payment status');
    }

    try {
      return await prisma.payment.update({
        where: { id },
        data: { status: status as PaymentStatus },
        include: {
          user: true,
        },
      });
    } catch (error) {
      return null;
    }
  }

  async getPaymentsByUserId(userId: string, pagination: PaginationOptions): Promise<Payment[]> {
    const { page = 1, limit = 10 } = pagination;
    const skip = (page - 1) * limit;

    // Validate user exists
    const user = await prisma.user.findUnique({
      where: { id: userId },
    });

    if (!user) {
      throw new Error('User not found');
    }

    return await prisma.payment.findMany({
      where: { userId },
      include: {
        user: true,
      },
      orderBy: {
        createdAt: 'desc',
      },
      skip,
      take: limit,
    });
  }

  async getPaymentStats(userId?: string) {
    const where: any = {};
    
    if (userId) {
      where.userId = userId;
    }

    const [total, pending, completed, failed] = await Promise.all([
      prisma.payment.count({ where }),
      prisma.payment.count({ where: { ...where, status: PaymentStatus.PENDING } }),
      prisma.payment.count({ where: { ...where, status: PaymentStatus.COMPLETED } }),
      prisma.payment.count({ where: { ...where, status: PaymentStatus.FAILED } }),
    ]);

    const totalAmount = await prisma.payment.aggregate({
      where: { ...where, status: PaymentStatus.COMPLETED },
      _sum: { amount: true },
    });

    return {
      total,
      pending,
      completed,
      failed,
      totalAmount: totalAmount._sum.amount || 0,
    };
  }
}
